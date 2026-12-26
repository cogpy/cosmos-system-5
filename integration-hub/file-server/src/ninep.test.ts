import * as net from 'net';
import { AddressInfo } from 'net';
import { UNITS, kindOf } from '@cosmos/cognitive-core-shared-libraries';
import { Dir, createFileServer } from './ninep';
import { shape, systemTree } from './tree';

const u16 = (n: number) => { const b = Buffer.alloc(2); b.writeUInt16LE(n); return b; };
const u32 = (n: number) => { const b = Buffer.alloc(4); b.writeUInt32LE(n); return b; };
const u64 = (n: number) => { const b = Buffer.alloc(8); b.writeBigUInt64LE(BigInt(n)); return b; };
const text = (s: string) => Buffer.concat([u16(Buffer.byteLength(s)), Buffer.from(s)]);

/** Just enough of a 9P client: sends raw messages and pairs replies by tag. */
class Client {
  private input = Buffer.alloc(0);
  private readonly waiting = new Map<number, (m: { type: number; body: Buffer }) => void>();
  private tag = 0;
  private fid = 10;
  readonly closed: Promise<void>;

  constructor(readonly socket: net.Socket) {
    this.closed = new Promise(resolve => socket.on('close', () => resolve()));
    socket.on('error', () => undefined);
    socket.on('data', chunk => {
      this.input = Buffer.concat([this.input, chunk]);
      while (this.input.length >= 4 && this.input.length >= this.input.readUInt32LE(0)) {
        const m = this.input.subarray(0, this.input.readUInt32LE(0));
        this.input = this.input.subarray(m.length);
        this.waiting.get(m.readUInt16LE(5))?.({ type: m.readUInt8(4), body: m.subarray(7) });
      }
    });
  }

  frame(type: number, tag: number, ...parts: Buffer[]): Buffer {
    const body = Buffer.concat(parts);
    return Buffer.concat([u32(7 + body.length), Buffer.from([type]), u16(tag), body]);
  }

  async rpc(type: number, ...parts: Buffer[]): Promise<Buffer> {
    const tag = this.tag++;
    const reply = new Promise<{ type: number; body: Buffer }>(resolve => this.waiting.set(tag, resolve));
    this.socket.write(this.frame(type, tag, ...parts));
    const { type: got, body } = await reply;
    if (got === 107) throw new Error(body.toString('utf8', 2));
    expect(got).toBe(type + 1);
    return body;
  }

  async start(size = 8192, version = '9P2000'): Promise<string> {
    const reply = await this.rpc(100, u32(size), text(version));
    if (reply.toString('utf8', 6) === '9P2000') await this.rpc(104, u32(0), u32(0xffffffff), text('me'), text(''));
    return `${reply.readUInt32LE(0)} ${reply.toString('utf8', 6)}`;
  }

  async walk(path: string): Promise<number> {
    const names = path.split('/').filter(Boolean);
    const fid = this.fid++;
    const reply = await this.rpc(110, u32(0), u32(fid), u16(names.length), ...names.map(text));
    if (reply.readUInt16LE(0) < names.length) throw new Error(`stopped after ${reply.readUInt16LE(0)}`);
    return fid;
  }

  async readAll(path: string, count = 4096): Promise<Buffer> {
    const fid = await this.walk(path);
    await this.rpc(112, u32(fid), Buffer.from([0]));
    const chunks: Buffer[] = [];
    for (let offset = 0; ;) {
      const chunk = (await this.rpc(116, u32(fid), u64(offset), u32(count))).subarray(4);
      if (chunk.length === 0) break;
      chunks.push(chunk);
      offset += chunk.length;
    }
    await this.rpc(120, u32(fid));
    return Buffer.concat(chunks);
  }

  cat = (path: string, count?: number) => this.readAll(path, count).then(b => b.toString());

  async ls(path: string, count?: number): Promise<string[]> {
    const data = await this.readAll(path, count);
    const names: string[] = [];
    for (let at = 0; at < data.length; at += 2 + data.readUInt16LE(at)) {
      const length = data.readUInt16LE(at + 41);
      names.push(data.toString('utf8', at + 43, at + 43 + length));
    }
    return names;
  }
}

describe('the file server', () => {
  const servers: net.Server[] = [];
  const clients: Client[] = [];

  const connect = async (root: Dir) => {
    const server = createFileServer(root);
    servers.push(server);
    await new Promise<void>(resolve => server.listen(0, '127.0.0.1', resolve));
    const client = new Client(net.connect((server.address() as AddressInfo).port, '127.0.0.1'));
    clients.push(client);
    return client;
  };

  afterEach(() => {
    clients.splice(0).forEach(c => c.socket.destroy());
    servers.splice(0).forEach(s => s.close());
  });

  const answer = async (host: string, term: number, route: string) => {
    if (term === 36) throw new Error('down');
    return { host, term, route };
  };
  const tree = systemTree(['a', 'b'], answer, 1000);

  it('agrees on plain 9P2000, also with a client that offers more', async () => {
    expect(await (await connect(tree)).start(8192)).toBe('8192 9P2000');
    expect(await (await connect(tree)).start(1 << 20, '9P2000.L')).toBe('65536 9P2000');
    expect(await (await connect(tree)).start(8192, 'nonsense')).toBe('8192 unknown');
  });

  it('lists the hosts, and in each the 28 units the gateway sees', async () => {
    const c = await connect(tree);
    await c.start();
    expect(await c.ls('/')).toEqual(['clock', 'a', 'b']);
    const terms = (await c.ls('/a')).map(Number);
    expect(terms).toHaveLength(28);
    expect(terms.filter(t => UNITS.find(u => u.term === t)!.copy === 'closed')).toEqual([]);
    expect(await c.ls('/a/27')).toEqual(['about', 'neighbours', 'health', 'state', 'shape']);
    expect(await c.ls('/a/40')).not.toContain('state');
  });

  it('lists a directory the same however small the reads', async () => {
    const c = await connect(tree);
    await c.start();
    expect(await c.ls('/a', 100)).toEqual(await c.ls('/a'));
    await expect(c.ls('/a', 20)).rejects.toThrow('too small');
  });

  it('reads files, in pieces if asked', async () => {
    const c = await connect(tree);
    await c.start();
    expect(JSON.parse(await c.cat('/b/27/state', 7))).toEqual({ host: 'b', term: 27, route: '/state' });
    expect(await c.cat('/a/27/neighbours')).toBe('b/36 6T3-3-3 3S b-processing-director\na/61 6T3-3-1 3S closed-processing-director\n');
    expect(JSON.parse(await c.cat('/clock')).stageMs).toBe(1000);
  });

  it('says so when a unit is down, and keeps serving', async () => {
    const c = await connect(tree);
    await c.start();
    await expect(c.cat('/a/36/health')).rejects.toThrow('the unit does not answer');
    expect(await c.cat('/a/36/about')).toContain('term 36\nkind open\ncopy open\ncode 6T3-3-3\nname Idea Transference, Facing Routines, Answered by Form\n');
  });

  it('refuses the closed copy by having no such name', async () => {
    const c = await connect(tree);
    await c.start();
    await expect(c.walk('/a/61')).rejects.toThrow('stopped after 1');
    await expect(c.walk('/nowhere')).rejects.toThrow('file does not exist');
    expect(await c.walk('/a/../../b/27')).toBeGreaterThan(0);
  });

  it('refuses every kind of change', async () => {
    const c = await connect(tree);
    await c.start();
    const fid = await c.walk('/a/27/state');
    for (const mode of [1, 2, 0x10, 0x40]) {
      await expect(c.rpc(112, u32(fid), Buffer.from([mode]))).rejects.toThrow('read-only');
    }
    await expect(c.rpc(118, u32(fid), u64(0), u32(1), Buffer.from('x'))).rejects.toThrow('read-only');
    await expect(c.rpc(114, u32(await c.walk('/a')), text('x'), u32(0o644), Buffer.from([1]))).rejects.toThrow('read-only');
    await expect(c.rpc(122, u32(fid))).rejects.toThrow('read-only');
  });

  it('answers a flush, and drops the request it flushed', async () => {
    let release: (content: string) => void = () => undefined;
    const c = await connect({ name: '', children: [{ name: 'slow', read: () => new Promise<string>(r => { release = r; }) }] });
    await c.start();
    const fid = await c.walk('/slow');
    let opened = false;
    void c.rpc(112, u32(fid), Buffer.from([0])).then(() => { opened = true; });
    await c.rpc(108, u16(3)); // version, attach and walk used tags 0 to 2
    release('late');
    await c.walk('/slow');
    expect(opened).toBe(false);
  });

  it('survives malformed messages', async () => {
    const c = await connect(tree);
    await c.start();
    await expect(c.rpc(110, u32(0))).rejects.toThrow('bad message');
    await expect(c.rpc(110, u32(0), u32(9), u16(1), u16(500))).rejects.toThrow('bad message');
    await expect(c.rpc(99)).rejects.toThrow('unknown message');
    c.socket.write(u32(0xfffffff0));
    await c.closed;
    const again = new Client(net.connect((servers[0].address() as AddressInfo).port, '127.0.0.1'));
    clients.push(again);
    expect(await again.start()).toBe('8192 9P2000');
  });
});

describe('a term as directories', () => {
  it('shows its kind when listed, for all 48', () => {
    for (const { term } of UNITS) {
      const top = shape('shape', term).children as Dir[];
      const kind = top.some(d => d.children.length === 0) ? 'open' : top.length === 1 ? 'closed' : 'bridge';
      expect(kind).toBe(kindOf(term));
      expect(new Set(top.map(d => d.name)).size).toBe(top.length);
    }
  });
});
