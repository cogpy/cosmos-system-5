import { RequestListener } from 'http';
import { BaseService, ServiceMessage } from '../base-service';
import { createServiceId } from '../communication';
import { stageLength, untilTurn } from './clock';
import { Host, Perspective, UNITS, children, crosses, place, unitFor } from './system6';
import { ask, serve } from './wire';

/**
 * How work travels through System 6.
 *
 * An open unit does some work and signals its bridges. A bridge between the
 * copies reflects that work to the closed twin, which repeats it and signals
 * back. Both signals carry the same task id, so results are joined only with
 * the result of the same work.
 *
 * With two hosts the bridge belongs to the observer: it hears what the other
 * host's open copy did, and has its own closed copy do the same.
 */

/** Something a unit did: one message for a service, one task per input for a bridge. */
export interface Task {
  id: string;
  message?: ServiceMessage;
  parts?: Record<number, Task>;
}

export interface Signal {
  from: number;
  task: Task;
  result: unknown;
}

/** Deliver a body to a unit of a host. Must not reject. */
export type Send = (host: Host, term: number, path: 'signal' | 'reflect', body: unknown) => Promise<void>;

/** Read from SYSTEM6_HOST and SYSTEM6_PEER; a host with no peer mirrors itself. */
export function perspective(env: NodeJS.ProcessEnv = process.env): Perspective {
  const self = env.SYSTEM6_HOST || 'a';
  const peer = env.SYSTEM6_PEER || self;
  for (const host of [self, peer]) {
    if (host !== 'a' && host !== 'b') throw new RangeError(`Unknown host "${host}": use a or b`);
  }
  return { self, peer } as Perspective;
}

const SEND_TIMEOUT_MS = 3000;

export const sendHttp: Send = async (host, term, path, body) => {
  try {
    const status = await ask(host, term, 'POST', `/${path}`, body, SEND_TIMEOUT_MS);
    if (status < 200 || status > 299) throw new Error(`HTTP ${status}`);
  } catch (error) {
    console.error(JSON.stringify({ level: 'warn', message: `Could not ${path} ${term} on host ${host}`, error: String(error) }));
  }
};

/** The closed unit that mirrors an open one: 2x -> prime(x). */
export const twinOf = (open: number): number => place('closed', open / 2);

/** The open unit that a closed one mirrors: prime(x) -> 2x. */
export const originOf = (closed: number): number => place('open', children(closed)[0]);

/** Tell every bridge that joins this unit; bridges between the copies are the peer's. */
export const announce = (signal: Signal, send: Send = sendHttp, view = perspective()): Promise<void[]> =>
  Promise.all(UNITS.filter(u => u.inputs.includes(signal.from))
    .map(u => send(crosses(unitFor(signal.from), u) ? view.peer : view.self, u.term, 'signal', signal)));

/** A map that forgets its oldest entries, so work that never completes cannot pile up. */
export class Recent<V> extends Map<string, V> {
  constructor(private readonly limit = 500) {
    super();
  }

  set(key: string, value: V): this {
    super.set(key, value);
    if (this.size > this.limit) this.delete(this.keys().next().value as string);
    return this;
  }
}

/** Messages that only read. They are not work, so they are neither signalled nor reflected. */
const READS = /^GET_|_STATUS$/;

/** Services report some failures as a payload with an `error` instead of throwing. */
const failed = (payload: unknown): boolean =>
  typeof payload === 'object' && payload !== null && Boolean((payload as { error?: unknown }).error);

interface App extends RequestListener {
  get(path: string, handler: (req: unknown, res: { json(body: unknown): unknown }) => void): unknown;
  post(path: string, handler: (req: { body: { task?: Task } }, res: { sendStatus(code: number): unknown }) => void): unknown;
}

/**
 * Connect a service to its bridges, and let it say which term it is. Does nothing unless SYSTEM6_TERM is set, so
 * System 5 alone behaves as before. Only a closed service accepts reflected work.
 *
 * With a clock (CLOCK_STAGE_MS), a finished result is held until the service's turn
 * and then signalled. The work itself, and the reply to whoever asked, never wait.
 */
export function joinSystem6(
  app: App, service: BaseService, term = Number(process.env.SYSTEM6_TERM), send: Send = sendHttp, view = perspective(),
  stageMs = stageLength()
): void {
  if (!term) return;
  const { label, title, copy } = unitFor(term);
  serve(app, view.self, term);
  app.get('/term', (req, res) => res.json({ term, ...title, label: label?.code ?? null, copy }));
  const run = service.process.bind(service);

  // Not message.id: some services number requests by the millisecond, so two can share one
  const perform = async (message: ServiceMessage, id: string) => {
    const task: Task = { id, message: JSON.parse(JSON.stringify(message)) };
    const response = await run(message);
    if (response && !READS.test(message.type) && !failed(response.payload)) {
      const signal: Signal = { from: term, task, result: response.payload };
      const wait = stageMs && label ? untilTurn(label, Date.now(), stageMs) : 0;
      if (wait > 0) setTimeout(() => void announce(signal, send, view), wait).unref();
      else void announce(signal, send, view);
    }
    return response;
  };
  service.process = message => perform(message, createServiceId());

  if (copy !== 'closed') return;
  const seen = new Recent<true>();
  app.post('/reflect', (req, res) => {
    const task = req.body.task;
    if (!task?.message) return void res.sendStatus(400);
    res.sendStatus(202);
    if (seen.has(task.id)) return; // several bridges may reflect the same work
    seen.set(task.id, true);
    perform({ ...task.message, timestamp: new Date(task.message.timestamp) }, task.id)
      .catch(error => console.error(JSON.stringify({ level: 'error', message: 'Reflected work failed', term, error: String(error) })));
  });
}
