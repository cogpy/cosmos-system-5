import * as net from 'net';

/**
 * A read-only 9P2000 server: the file protocol of Plan 9 and Inferno, which Linux
 * can also mount. See section 5 of the Plan 9 manual.
 */

/** A directory has children; a file is read afresh each time it is opened. */
export interface Dir {
  name: string;
  children: Node[];
}
export interface File {
  name: string;
  read: () => string | Promise<string>;
}
export type Node = Dir | File;

const isDir = (node: Node): node is Dir => 'children' in node;

const VERSION = '9P2000';
const HEADER = 7;
const MAX_MESSAGE = 65536;
const MIN_MESSAGE = 256;
const MAX_FIDS = 4096;
const READ_OVERHEAD = 11;
const DMDIR = 0x80000000;
const QTDIR = 0x80;
const NO_FID = 0xffffffff;

const T = {
  version: 100, auth: 102, attach: 104, flush: 108, walk: 110, open: 112, create: 114,
  read: 116, write: 118, clunk: 120, remove: 122, stat: 124, wstat: 126
} as const;
const RERROR = 107;

/** How long one reading of a file stands, so that its length and its contents agree. */
const SNAPSHOT_MS = 500;

interface Entry {
  node: Node;
  /** The root is its own parent. */
  parent: Entry;
  path: number;
  children: Entry[];
  snapshot?: { at: number; content: Promise<Buffer> };
}

interface Fid {
  entry: Entry;
  open?: Buffer | Buffer[];
  /** Where the next piece of an open directory begins. */
  next: { offset: number; index: number };
}

class Reader {
  private at = 0;
  constructor(private readonly data: Buffer) {}
  u8 = () => this.data.readUInt8(this.move(1));
  u16 = () => this.data.readUInt16LE(this.move(2));
  u32 = () => this.data.readUInt32LE(this.move(4));
  u64 = () => Number(this.data.readBigUInt64LE(this.move(8)));
  text = () => {
    const length = this.u16();
    const from = this.move(length);
    return this.data.toString('utf8', from, from + length);
  };
  private move(by: number): number {
    const from = this.at;
    this.at += by;
    if (this.at > this.data.length) throw new Error('bad message');
    return from;
  }
}

const u8 = (n: number) => Buffer.from([n]);
const u16 = (n: number) => { const b = Buffer.alloc(2); b.writeUInt16LE(n); return b; };
const u32 = (n: number) => { const b = Buffer.alloc(4); b.writeUInt32LE(n >>> 0); return b; };
const u64 = (n: number) => { const b = Buffer.alloc(8); b.writeBigUInt64LE(BigInt(n)); return b; };
const text = (s: string) => { const b = Buffer.from(s); return Buffer.concat([u16(b.length), b]); };
const sized = (b: Buffer) => Buffer.concat([u16(b.length), b]);

function index(root: Dir): Entry {
  let paths = 0;
  const visit = (node: Node, parent?: Entry): Entry => {
    const entry = { node, path: paths++, children: [] } as unknown as Entry;
    entry.parent = parent ?? entry;
    if (isDir(node)) entry.children = node.children.map(child => visit(child, entry));
    return entry;
  };
  return visit(root);
}

const contentOf = (entry: Entry): Promise<Buffer> => {
  const now = Date.now();
  if (!entry.snapshot || now - entry.snapshot.at > SNAPSHOT_MS) {
    const file = entry.node as File;
    const content = Promise.resolve().then(file.read).then(s => Buffer.from(s));
    content.catch(() => undefined); // reported to whoever opens it
    entry.snapshot = { at: now, content };
  }
  return entry.snapshot.content;
};

const started = Math.floor(Date.now() / 1000);

const qid = (entry: Entry) => Buffer.concat([u8(isDir(entry.node) ? QTDIR : 0), u32(0), u64(entry.path)]);

const stat = (entry: Entry, length: number) => sized(Buffer.concat([
  u16(0), u32(0), qid(entry),
  u32(isDir(entry.node) ? DMDIR + 0o555 : 0o444),
  u32(started), u32(started), u64(length),
  text(entry.node.name || '/'), text('system6'), text('system6'), text('system6')
]));

/** One client. Requests are answered as they finish, so a slow unit holds up only its own reader. */
class Session {
  private limit = MAX_MESSAGE;
  private readonly fids = new Map<number, Fid>();
  /** The request holding each tag. Flushing a tag drops its holder, and so its answer. */
  private readonly pending = new Map<number, symbol>();
  private input = Buffer.alloc(0);

  constructor(private readonly root: Entry, private readonly socket: net.Socket) {
    socket.on('data', chunk => this.receive(chunk));
    socket.on('error', () => socket.destroy());
  }

  private receive(chunk: Buffer): void {
    this.input = Buffer.concat([this.input, chunk]);
    while (this.input.length >= 4) {
      const size = this.input.readUInt32LE(0);
      if (size < HEADER || size > this.limit) return void this.socket.destroy();
      if (this.input.length < size) return;
      const message = this.input.subarray(4, size);
      this.input = this.input.subarray(size);
      void this.answer(message.readUInt8(0), message.readUInt16LE(1), message.subarray(3));
    }
  }

  private async answer(type: number, tag: number, body: Buffer): Promise<void> {
    const request = Symbol();
    this.pending.set(tag, request);
    let reply: [number, Buffer];
    try {
      reply = [type + 1, await this.handle(type, new Reader(body))];
    } catch (error) {
      reply = [RERROR, text((error as Error).message.slice(0, 128))];
    }
    if (this.pending.get(tag) !== request) return;
    this.pending.delete(tag);
    this.socket.write(Buffer.concat([u32(HEADER + reply[1].length), u8(reply[0]), u16(tag), reply[1]]));
  }

  private async handle(type: number, r: Reader): Promise<Buffer> {
    switch (type) {
      case T.version: {
        const size = r.u32();
        const version = r.text();
        if (size < MIN_MESSAGE) throw new Error('message size too small');
        this.limit = Math.min(size, MAX_MESSAGE);
        this.fids.clear();
        // Linux offers 9P2000.L first and accepts the plain protocol in return
        return Buffer.concat([u32(this.limit), text(version.startsWith(VERSION) ? VERSION : 'unknown')]);
      }
      case T.auth:
        throw new Error('no authentication required');
      case T.attach: {
        const fid = r.u32();
        if (r.u32() !== NO_FID) throw new Error('no authentication required');
        this.put(fid, this.root);
        return qid(this.root);
      }
      case T.flush:
        this.pending.delete(r.u16());
        return Buffer.alloc(0);
      case T.walk: {
        const from = r.u32();
        const to = r.u32();
        const names = Array.from({ length: r.u16() }, r.text);
        return this.walk(from, to, names);
      }
      case T.open:
        return this.open(this.get(r.u32()), r.u8());
      case T.read:
        return this.read(this.get(r.u32()), r.u64(), r.u32());
      case T.clunk: {
        const fid = r.u32();
        this.get(fid);
        this.fids.delete(fid);
        return Buffer.alloc(0);
      }
      case T.stat: {
        const { entry } = this.get(r.u32());
        // A file that cannot be read now still has a name and a mode
        const length = isDir(entry.node) ? 0 : await contentOf(entry).then(b => b.length, () => 0);
        return sized(stat(entry, length));
      }
      case T.remove:
        this.fids.delete(r.u32()); // the protocol gives up the fid even when refused
        throw new Error('read-only file tree');
      case T.create:
      case T.write:
      case T.wstat:
        throw new Error('read-only file tree');
      default:
        throw new Error('unknown message');
    }
  }

  private get(fid: number): Fid {
    const found = this.fids.get(fid);
    if (!found) throw new Error('unknown fid');
    return found;
  }

  private put(fid: number, entry: Entry): void {
    if (this.fids.has(fid)) throw new Error('fid in use');
    if (this.fids.size >= MAX_FIDS) throw new Error('too many open files');
    this.fids.set(fid, { entry, next: { offset: 0, index: 0 } });
  }

  private walk(from: number, to: number, names: string[]): Buffer {
    const start = this.get(from);
    if (start.open) throw new Error('cannot walk an open file');
    if (names.length > 16) throw new Error('too many names in walk');
    let entry = start.entry;
    const passed: Buffer[] = [];
    for (const name of names) {
      const next = name === '..' ? entry.parent : entry.children.find(c => c.node.name === name);
      if (!next) break;
      entry = next;
      passed.push(qid(entry));
    }
    if (names.length > 0 && passed.length === 0) throw new Error('file does not exist');
    if (passed.length === names.length) {
      if (from === to) this.fids.delete(from);
      this.put(to, entry);
    }
    return Buffer.concat([u16(passed.length), ...passed]);
  }

  private async open(fid: Fid, mode: number): Promise<Buffer> {
    if (fid.open) throw new Error('already open');
    const reading = mode === 0 || (mode === 3 && isDir(fid.entry.node));
    if (!reading) throw new Error('read-only file tree');
    fid.open = isDir(fid.entry.node) ? fid.entry.children.map(c => stat(c, 0)) : await contentOf(fid.entry);
    return Buffer.concat([qid(fid.entry), u32(this.limit - READ_OVERHEAD)]);
  }

  private read(fid: Fid, offset: number, count: number): Buffer {
    if (!fid.open) throw new Error('file is not open');
    const most = Math.min(count, this.limit - READ_OVERHEAD);
    let data: Buffer;
    if (Buffer.isBuffer(fid.open)) {
      data = fid.open.subarray(offset, offset + most);
    } else {
      // A directory is read from the start or from where the last read ended, in whole entries
      if (offset === 0) fid.next = { offset: 0, index: 0 };
      if (offset !== fid.next.offset) throw new Error('bad offset in directory read');
      const taken: Buffer[] = [];
      let size = 0;
      for (let i = fid.next.index; i < fid.open.length && size + fid.open[i].length <= most; i++) {
        taken.push(fid.open[i]);
        size += fid.open[i].length;
      }
      // An empty answer would mean the end of the directory
      if (taken.length === 0 && fid.next.index < fid.open.length) throw new Error('read too small for a directory entry');
      fid.next = { offset: offset + size, index: fid.next.index + taken.length };
      data = Buffer.concat(taken);
    }
    return Buffer.concat([u32(data.length), data]);
  }
}

export function createFileServer(root: Dir): net.Server {
  const entries = index(root);
  return net.createServer(socket => void new Session(entries, socket));
}
