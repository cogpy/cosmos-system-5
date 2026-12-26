#!/usr/bin/env ts-node
/**
 * Runs System 6 without containers, in the manner of Plan 9: every unit gets its own
 * namespace, and can reach only what is mounted there.
 *
 *   npm run system6:build             # compile what the launcher runs
 *   npm run system6:ns                # one host, gateway on port 3000
 *   npm run system6:ns -- --hosts 2   # two hosts mirroring each other, ports 3000 and 3100
 *
 * Each unit has an empty network, so a port leads nowhere, and a private directory
 * tree <root>/<host>/<term>, each holding one socket. That tree contains its own
 * directory and its neighbours' in the tree of terms (viewOf). The closed copy is
 * mounted only for closed units and the bridges between the copies; for everything
 * else it has no name. Only the gateways and the file server use the machine's network.
 *
 * Needs Linux (WSL2 is fine). Without root it uses a user namespace.
 */
import { ChildProcess, execFileSync, spawn, spawnSync } from 'child_process';
import * as fs from 'fs';
import * as http from 'http';
import * as os from 'os';
import * as path from 'path';
import { Host, UNITS, nameOf } from '../cognitive-core/shared-libraries/src/system6';
import { Place, directoryOf, gatewayView, viewOf } from '../cognitive-core/shared-libraries/src/wire';

const REPO = path.join(__dirname, '..');
const GATEWAY = 'integration-hub/api-gateway';
const FILES = 'integration-hub/file-server';
const FILES_PORT = '5640';
const SHARED = 'cognitive-core/shared-libraries';
const PACKAGES = [...new Set(UNITS.map(u => u.path)), GATEWAY, FILES];
const READY_TIMEOUT_MS = 60000;

// Mount the unit's places into an empty view, hide the
// originals, then become the unit.
const ENTER = `
set -e
root=$1; shift
mount --make-rprivate /
mount -t tmpfs view "$root/view"
for place in $PLACES; do mkdir -p "$root/view/$place"; mount --bind "$root/all/$place" "$root/view/$place"; done
mount -t tmpfs hidden "$root/all"
exec "$@"
`;

function fail(message: string): never {
  console.error(message);
  process.exit(1);
}

function build(): void {
  for (const pkg of [SHARED, ...PACKAGES]) {
    console.log(`building ${pkg}`);
    execFileSync('npm', ['run', '-s', 'build', '-w', pkg], { cwd: REPO, stdio: 'inherit' });
  }
}

function check(): string[] {
  if (process.platform !== 'linux') fail('Namespaces need Linux. On Windows, run this inside WSL2; elsewhere, use npm run system6:up.');
  const missing = PACKAGES.filter(p => !fs.existsSync(path.join(REPO, p, 'dist/index.js')));
  if (missing.length > 0) fail(`Not built yet: ${missing.join(', ')}\nRun: npm run system6:build`);
  const flags = process.getuid?.() === 0 ? ['-m'] : ['-r', '-m'];
  const trial = spawnSync('unshare', [...flags, '-n', 'mount', '--make-rprivate', '/'], { encoding: 'utf8' });
  if (trial.status !== 0) {
    fail(`This system does not allow new namespaces here: ${trial.error?.message ?? trial.stderr.trim()}\nTry again as root, or use npm run system6:up.`);
  }
  return flags;
}

const healthy = (socketPath: string): Promise<boolean> => new Promise(resolve => {
  http.get({ socketPath, path: '/health', agent: false }, response => {
    response.resume();
    resolve(response.statusCode === 200);
  }).on('error', () => resolve(false));
});

async function run(hosts: Host[]): Promise<void> {
  const flags = check();
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 's6-'));
  const all = path.join(root, 'all');
  const logs = path.join(os.tmpdir(), `system6-logs-${os.userInfo().username}`);
  fs.mkdirSync(path.join(root, 'view'));
  fs.mkdirSync(logs, { recursive: true });

  const children = new Map<string, ChildProcess>();
  let stopping = false;
  const stop = (code: number) => {
    if (stopping) return;
    stopping = true;
    for (const child of children.values()) child.kill('SIGTERM');
    setTimeout(() => {
      for (const child of children.values()) if (child.exitCode === null) child.kill('SIGKILL');
      fs.rmSync(root, { recursive: true, force: true });
      process.exit(code);
    }, 1500);
  };
  process.on('SIGINT', () => stop(0));
  process.on('SIGTERM', () => stop(0));

  const start = (name: string, pkg: string, places: Place[], ownNetwork: boolean, env: NodeJS.ProcessEnv) => {
    const log = path.join(logs, `${name}.log`);
    const out = fs.openSync(log, 'w');
    const child = spawn('unshare', [...flags, ...(ownNetwork ? ['-n'] : []), 'sh', '-c', ENTER, 'enter', root, process.execPath, 'dist/index.js'], {
      cwd: path.join(REPO, pkg),
      stdio: ['ignore', out, out],
      env: {
        CLOCK_STAGE_MS: '1000', NODE_ENV: 'development', ...process.env, ...env,
        SYSTEM6_ROOT: path.join(root, 'view'),
        PLACES: places.map(p => `${p.host}/${p.term}`).join(' ')
      }
    });
    fs.closeSync(out);
    children.set(name, child);
    child.on('exit', code => {
      if (!stopping) console.error(`${name} stopped (code ${code}); see ${log}`);
    });
  };

  for (const host of hosts) for (const u of UNITS) fs.mkdirSync(directoryOf(all, host, u.term), { recursive: true });

  for (const host of hosts) {
    const peer = hosts.find(h => h !== host) ?? host;
    for (const u of UNITS) {
      start(nameOf(u, host), u.path, viewOf(u, host, peer), true, {
        PORT: String(u.port), SERVICE_TYPE: u.type, SYSTEM6_TERM: String(u.term), SYSTEM6_HOST: host, SYSTEM6_PEER: peer,
        ...(u.inputs.length > 0 ? { PROBE_INTERVAL_MS: '15000' } : {})
      });
    }
    start(`gateway-${host}`, GATEWAY, gatewayView(host), false, {
      PORT: host === 'a' ? '3000' : '3100', SYSTEM6_HOST: host,
      BRIDGES: UNITS.filter(u => u.inputs.length > 0 && u.copy !== 'closed').map(u => u.term).join(',')
    });
  }

  // The file tree shows what the gateways see, for every host
  start('files', FILES, hosts.flatMap(gatewayView), false, { PORT: FILES_PORT, SYSTEM6_HOSTS: hosts.join(' ') });

  const sockets = hosts.flatMap(h => UNITS.map(u => path.join(directoryOf(all, h, u.term), 'http')));
  const deadline = Date.now() + READY_TIMEOUT_MS;
  let up = 0;
  while (up < sockets.length && Date.now() < deadline && !stopping) {
    up = (await Promise.all(sockets.map(healthy))).filter(Boolean).length;
    if (up < sockets.length) await new Promise(resolve => setTimeout(resolve, 250));
  }
  if (stopping) return;
  if (up < sockets.length) {
    console.error(`Only ${up} of ${sockets.length} units answered; see ${logs}`);
    return stop(1);
  }
  const ports = hosts.map(h => `http://localhost:${h === 'a' ? 3000 : 3100}`).join(' and ');
  console.log(`${up} units up. Gateway: ${ports}\nFiles: 9P2000 on port ${FILES_PORT}\nLogs: ${logs}\nTree: ${all}\nStop with Ctrl-C.`);
}

const [command, value] = process.argv.slice(2);
if (command === 'build') build();
else if (command === undefined || (command === '--hosts' && value === '1')) void run(['a']);
else if (command === '--hosts' && value === '2') void run(['a', 'b']);
else fail('usage: system6-ns.ts [build | --hosts 1|2]');
