import * as fs from 'fs';
import * as http from 'http';
import * as os from 'os';
import * as path from 'path';
import { UNITS, unitFor } from '../src/system6';
import { addressOf, ask, directoryOf, gatewayView, serve, viewOf } from '../src/wire';

const names = (term: number, self: 'a' | 'b' = 'a', peer: 'a' | 'b' = 'a') =>
  viewOf(unitFor(term), self, peer).map(p => `${p.host}/${p.term}`);

describe('what a unit can see', () => {
  test('a service sees itself and the bridges that join it', () => {
    expect(names(36)).toEqual(['a/36', 'a/27', 'a/30', 'a/42']);
  });

  test('a bridge between the copies also sees its inputs', () => {
    expect(names(27)).toEqual(['a/27', 'a/36', 'a/61']);
  });

  test('the closed copy is in sight only of itself and the 8 bridges', () => {
    const closed = new Set(UNITS.filter(u => u.copy === 'closed').map(u => u.term));
    for (const u of UNITS) {
      const sees = viewOf(u, 'a', 'a').some(p => closed.has(p.term));
      expect(sees).toBe(u.copy !== 'open');
    }
    expect(gatewayView('a').some(p => closed.has(p.term))).toBe(false);
  });

  test('sight is mutual', () => {
    for (const u of UNITS) {
      for (const p of viewOf(u, 'a', 'b')) {
        const back = viewOf(unitFor(p.term), p.host, p.host === 'a' ? 'b' : 'a');
        expect(back).toContainEqual({ host: 'a', term: u.term });
      }
    }
  });

  test("with two hosts, neither sees the other's closed copy", () => {
    expect(names(36, 'a', 'b')).toEqual(['a/36', 'b/27', 'a/30', 'a/42']);
    expect(names(27, 'b', 'a')).toEqual(['b/27', 'a/36', 'b/61']);
    for (const u of UNITS) {
      expect(viewOf(u, 'a', 'b').filter(p => p.host === 'b' && unitFor(p.term).copy === 'closed')).toEqual([]);
    }
  });
});

describe('reaching a unit', () => {
  test('by network without a root, by name with one', () => {
    expect(addressOf('b', 36, '')).toEqual({ hostname: 'b-processing-director', port: 3002 });
    expect(addressOf('b', 36, '/r')).toEqual({ socketPath: '/r/b/36/http' });
  });

  test('a unit answers at its name, and an absent name cannot be asked', async () => {
    const root = fs.mkdtempSync(path.join(os.tmpdir(), 'wire-'));
    process.env.SYSTEM6_ROOT = root;
    let server: http.Server | undefined;
    try {
      fs.mkdirSync(directoryOf(root, 'a', 36), { recursive: true });
      const got: string[] = [];
      server = serve((req, res) => {
        req.on('data', chunk => got.push(`${req.method} ${req.url} ${chunk}`)).on('end', () => res.writeHead(202).end());
      }, 'a', 36);
      await new Promise(resolve => server!.once('listening', resolve));
      expect(await ask('a', 36, 'POST', '/signal', { x: 1 }, 1000)).toBe(202);
      expect(got).toEqual(['POST /signal {"x":1}']);
      await expect(ask('a', 61, 'GET', '/health', undefined, 1000)).rejects.toThrow('ENOENT');
    } finally {
      server?.close();
      delete process.env.SYSTEM6_ROOT;
      fs.rmSync(root, { recursive: true });
    }
  });
});
