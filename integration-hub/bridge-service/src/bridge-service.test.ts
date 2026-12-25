import {
  BaseService, Send, ServiceConfig, ServiceMessage, Signal, Task, UNITS, createMessage, joinSystem6, unitFor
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

/** All 48 units, joined by function calls instead of HTTP. */
function system() {
  const bridges = new Map<number, BridgeService>();
  const workers = new Map<number, Worker>();
  const reflectors = new Map<number, (task: Task) => void>();
  const send: Send = async (term, path, body) => {
    await Promise.resolve();
    const copy = JSON.parse(JSON.stringify(body));
    if (path === 'signal') bridges.get(term)!.receive(copy as Signal);
    else if (bridges.has(term)) bridges.get(term)!.reflect(copy.task);
    else reflectors.get(term)!(copy.task);
  };
  for (const unit of UNITS) {
    if (unit.inputs.length > 0) {
      bridges.set(unit.term, new BridgeService(config(unit.host), unit, 0, send));
    } else {
      const worker = new Worker(unit.term);
      const app = {
        post: (_: string, handler: (req: { body: { task?: Task } }, res: { sendStatus(code: number): unknown }) => void) =>
          reflectors.set(unit.term, task => handler({ body: { task } }, { sendStatus: () => undefined }))
      };
      joinSystem6(app, worker, unit.term, send);
      workers.set(unit.term, worker);
    }
  }
  const work = (term: number, n: string, type = 'WORK', extra = {}) =>
    workers.get(term)!.process(createMessage(type, { n, ...extra }, 'test'));
  return { bridges, workers, reflectors, work };
}

describe('System 6 signals', () => {
  beforeAll(() => void ['log', 'error'].forEach(m => jest.spyOn(console, m as 'log').mockImplementation(() => undefined)));
  afterAll(() => void jest.restoreAllMocks());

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
    const watched = UNITS.filter(u => u.copy === 'open' && u.inputs.length === 0 && UNITS.some(b => b.inputs.includes(u.term)));
    for (const u of watched) await work(u.term, `job-${u.term}`);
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
    const up = new Set(['http://processing-director:3002/health']);
    jest.spyOn(global, 'fetch').mockImplementation(async url => {
      if (!up.has(String(url))) throw new Error('down');
      return new Response('{}');
    });
    const bridge = new BridgeService(config('bridge-27'), unitFor(27));
    await bridge.probe();
    expect(bridge.getHealth()).toMatchObject({ status: 'degraded', dependencies: { 36: true, 61: false } });
    up.add('http://closed-processing-director:3002/health');
    await bridge.probe();
    expect(bridge.getHealth().status).toBe('healthy');
  });
});
