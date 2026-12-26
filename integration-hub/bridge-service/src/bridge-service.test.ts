import {
  BaseService, Perspective, Send, ServiceConfig, ServiceMessage, Signal, Task, UNITS, createMessage, joinSystem6, perspective, unitFor
} from '@cosmos/cognitive-core-shared-libraries';
import { BridgeService } from './bridge-service';

const config = (serviceName: string): ServiceConfig =>
  ({ port: 0, serviceName, triadType: 'bridge', serviceType: serviceName, environment: 'test' });

const settle = async () => {
  for (let i = 0; i < 50; i++) await new Promise(resolve => setImmediate(resolve));
};

/** Answers with its own term and what it was asked, and records each run. */
class Worker extends BaseService {
  readonly ran: string[] = [];
  constructor(private readonly term: number) { super(config(`worker-${term}`)); }
  async initialize() { /* nothing to set up */ }
  async shutdown() { /* nothing to stop */ }
  async process(message: ServiceMessage) {
    if (message.payload.fail === this.term) throw new Error('failed');
    if (message.payload.report === this.term) return createMessage('DONE', { error: 'failed' }, 'worker');
    this.ran.push(message.payload.n);
    return createMessage('DONE', { by: this.term, n: message.payload.n }, 'worker');
  }
}

type Handler = (req: { body: { task?: Task } }, res: { sendStatus(code: number): unknown }) => void;

/** One or two complete hosts, joined by function calls instead of HTTP. */
/** What each service answers when asked which term it is. */
const said = new Map<number, { path: string; body: unknown }>();

function hosts(...views: Perspective[]) {
  const all = Object.fromEntries(views.map(view => [view.self, {
    bridges: new Map<number, BridgeService>(),
    workers: new Map<number, Worker>(),
    reflectors: new Map<number, (task: Task) => void>(),
    work: async (term: number, n: string, type = 'WORK', extra = {}): Promise<ServiceMessage | null> =>
      all[view.self].workers.get(term)!.process(createMessage(type, { n, ...extra }, 'test'))
  }]));
  const send: Send = async (host, term, path, body) => {
    await Promise.resolve();
    const { bridges, reflectors } = all[host];
    const copy = JSON.parse(JSON.stringify(body));
    if (path === 'signal') bridges.get(term)!.receive(copy as Signal);
    else if (bridges.has(term)) bridges.get(term)!.reflect(copy.task);
    else reflectors.get(term)!(copy.task);
  };
  for (const view of views) {
    const { bridges, workers, reflectors } = all[view.self];
    for (const unit of UNITS) {
      if (unit.inputs.length > 0) {
        bridges.set(unit.term, new BridgeService(config(unit.host), unit, 0, send, view));
      } else {
        const worker = new Worker(unit.term);
        const app = Object.assign(() => undefined, {
          get: (path: string, answer: (req: unknown, res: { json(body: unknown): void }) => void) =>
            answer({}, { json: body => void said.set(unit.term, { path, body }) }),
          post: (_: string, handler: Handler) =>
            reflectors.set(unit.term, task => handler({ body: { task } }, { sendStatus: () => undefined }))
        });
        joinSystem6(app, worker, unit.term, send, view);
        workers.set(unit.term, worker);
      }
    }
  }
  return all;
}

const system = () => hosts({ self: 'a', peer: 'a' }).a;
const WATCHED = UNITS.filter(u => u.copy === 'open' && u.inputs.length === 0 && UNITS.some(b => b.inputs.includes(u.term)));

beforeEach(() => void ['log', 'error'].forEach(m => jest.spyOn(console, m as 'log').mockImplementation(() => undefined)));
afterEach(() => void jest.restoreAllMocks());

describe('System 6 signals', () => {
  it('lets every service say which term it is', () => {
    said.clear();
    system();
    expect(said.size).toBe(36);
    expect(said.get(36)).toEqual({
      path: '/term',
      body: { term: 36, code: '6T3-3-3', name: 'Idea Transference, Facing Routines, Answered by Form', label: '3S', copy: 'open' }
    });
  });

  it('repeats open work in the closed copy and joins the two results', async () => {
    const { bridges, workers, work } = system();
    await work(36, 'a');
    await settle();
    expect(workers.get(61)!.ran).toEqual(['a']);
    expect(bridges.get(27)!.state()).toMatchObject({
      cycle: 1, waitingFor: [36], lastJoin: { inputs: { 36: { by: 36, n: 'a' }, 61: { by: 61, n: 'a' } } }
    });
  });

  it('never joins results of different work', async () => {
    const { bridges, work } = system();
    jest.spyOn(Date, 'now').mockReturnValue(1); // same millisecond
    await Promise.all(['a', 'b', 'c'].map(n => work(36, n)));
    await settle();
    expect(bridges.get(27)!.state().cycle).toBe(3);
    const { 36: open, 61: closed } = bridges.get(27)!.state().lastJoin!.inputs as Record<number, { n: string }>;
    expect(open.n).toBe(closed.n);
  });

  it('carries work through both levels: every one of the 12 bridges fires', async () => {
    const { bridges, workers, work } = system();
    for (const u of WATCHED) await work(u.term, `job-${u.term}`);
    await settle();
    expect([...bridges].filter(([, b]) => b.state().cycle === 0).map(([term]) => term)).toEqual([]);
    expect(bridges.get(25)!.state().lastJoin!.inputs).toMatchObject({
      30: { 40: { by: 40, n: 'job-40' } }, 47: { 71: { by: 71, n: 'job-40' } }
    });
    // Several bridges reflect the same work, but each closed service does it once
    for (const w of workers.values()) expect(new Set(w.ran).size).toBe(w.ran.length);
  });

  it('does not signal or reflect reads', async () => {
    const { bridges, workers, work } = system();
    await work(36, 'a', 'GET_PLANS');
    await work(36, 'b', 'INTERFACE_STATUS');
    await settle();
    expect(workers.get(61)!.ran).toEqual([]);
    expect(bridges.get(27)!.state().cycle).toBe(0);
  });

  it('does not count work that reports an error', async () => {
    const { bridges, workers, work } = system();
    await work(36, 'a', 'WORK', { report: 36 });
    await settle();
    expect(workers.get(61)!.ran).toEqual([]);
    expect(bridges.get(30)!.state().waitingFor).toContain(36);
  });

  it.each(['fail', 'report'])('waits when the closed twin fails (%s), and recovers on the next work', async how => {
    const { bridges, work } = system();
    await work(36, 'a', 'WORK', { [how]: 61 });
    await settle();
    expect(bridges.get(27)!.state()).toMatchObject({ cycle: 0, waitingFor: [36] });
    await work(36, 'b');
    await settle();
    expect(bridges.get(27)!.state().lastJoin!.inputs).toMatchObject({ 36: { n: 'b' }, 61: { n: 'b' } });
  });

  it('accepts reflected work only in the closed copy', () => {
    const { bridges, reflectors } = system();
    expect([...reflectors.keys()].every(term => unitFor(term).copy === 'closed')).toBe(true);
    expect(() => bridges.get(30)!.reflect({ id: 'x', parts: {} })).toThrow(RangeError);
    expect(() => bridges.get(47)!.reflect({ id: 'x', parts: {} })).toThrow(RangeError);
  });

  it('rejects a signal from a term it does not join, or without a task', () => {
    const { bridges } = system();
    expect(() => bridges.get(27)!.receive({ from: 40, task: { id: 'x' }, result: 1 })).toThrow(RangeError);
    expect(() => bridges.get(27)!.receive({ from: 36 } as Signal)).toThrow(RangeError);
  });

  it('is degraded while an input does not answer the probe', async () => {
    const up = new Set(['b36']);
    const bridge = new BridgeService(config('bridge-27'), unitFor(27), 0, undefined, { self: 'a', peer: 'b' },
      async (host, term) => up.has(`${host}${term}`));
    await bridge.probe();
    expect(bridge.getHealth()).toMatchObject({ status: 'degraded', dependencies: { 36: true, 61: false } });
    up.add('a61');
    await bridge.probe();
    expect(bridge.getHealth().status).toBe('healthy');
  });
});

describe('two hosts mirroring each other', () => {
  const pair = () => hosts({ self: 'a', peer: 'b' }, { self: 'b', peer: 'a' });

  it("puts what one host did beside the other host's model of it", async () => {
    const { a, b } = pair();
    await a.work(36, 'by-a');
    await settle();
    // b saw it, and its closed copy did the same
    expect(b.workers.get(61)!.ran).toEqual(['by-a']);
    expect(b.bridges.get(27)!.state().lastJoin!.inputs).toEqual({ 36: { by: 36, n: 'by-a' }, 61: { by: 61, n: 'by-a' } });
    // nothing reached b's own open copy, or a's model of b
    expect(b.workers.get(36)!.ran).toEqual([]);
    expect(a.workers.get(61)!.ran).toEqual([]);
    expect(a.bridges.get(27)!.state().cycle).toBe(0);
  });

  it('keeps the two perspectives apart when both act', async () => {
    const { a, b } = pair();
    for (const u of WATCHED) await Promise.all([a.work(u.term, `a${u.term}`), b.work(u.term, `b${u.term}`)]);
    await settle();
    for (const [self, other] of [['a', 'b'], ['b', 'a']]) {
      const host = { a, b }[self]!;
      expect([...host.bridges].filter(([, x]) => x.state().cycle === 0).map(([term]) => term)).toEqual([]);
      for (const u of UNITS.filter(x => x.inputs.length === 0)) {
        const from = u.copy === 'open' ? self : other;
        expect(host.workers.get(u.term)!.ran.every(n => n.startsWith(from))).toBe(true);
      }
    }
  });
});

describe('perspective', () => {
  it('mirrors itself unless given a peer', () => {
    expect(perspective({})).toEqual({ self: 'a', peer: 'a' });
    expect(perspective({ SYSTEM6_HOST: 'b', SYSTEM6_PEER: 'a' })).toEqual({ self: 'b', peer: 'a' });
    expect(() => perspective({ SYSTEM6_HOST: 'c' })).toThrow(RangeError);
  });
});

describe('with the clock on', () => {
  afterEach(() => void jest.useRealTimers());

  it('answers at once but signals only when the turn comes', async () => {
    jest.useFakeTimers({ now: 0 }); // stage 1; autonomic-processing runs 5S, whose turn is stage 2
    const term = UNITS.find(u => u.host === 'autonomic-processing')!.term;
    const sent: number[] = [];
    const send: Send = async () => void sent.push(Date.now());
    const worker = new Worker(term);
    joinSystem6(Object.assign(() => undefined, { get: () => undefined, post: () => undefined }), worker, term, send, { self: 'a', peer: 'a' }, 1000);
    expect((await worker.process(createMessage('WORK', { n: 'a' }, 'test')))?.payload).toMatchObject({ n: 'a' });
    expect(sent).toEqual([]);
    await jest.advanceTimersByTimeAsync(999);
    expect(sent).toEqual([]);
    await jest.advanceTimersByTimeAsync(1);
    expect(sent).toEqual([1000]);
  });
});
