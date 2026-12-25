import { BaseService, ServiceMessage } from '../base-service';
import { createServiceId } from '../communication';
import { UNITS, children, place, unitFor } from './system6';

/**
 * How work travels through System 6.
 *
 * An open unit does some work and signals its bridges. A bridge between the
 * copies reflects that work to the closed twin, which repeats it and signals
 * back. Both signals carry the same task id, so results are joined only with
 * the result of the same work.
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

/** Deliver a body to a unit. Must not reject. */
export type Send = (term: number, path: 'signal' | 'reflect', body: unknown) => Promise<void>;

const SEND_TIMEOUT_MS = 3000;

export const urlOf = (term: number): string => {
  const { host, port } = unitFor(term);
  return `http://${host}:${port}`;
};

export const sendHttp: Send = async (term, path, body) => {
  try {
    const response = await fetch(`${urlOf(term)}/${path}`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(SEND_TIMEOUT_MS)
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
  } catch (error) {
    console.error(JSON.stringify({ level: 'warn', message: `Could not ${path} ${term}`, error: String(error) }));
  }
};

/** The closed unit that mirrors an open one: 2x -> prime(x). */
export const twinOf = (open: number): number => place('closed', open / 2);

/** The open unit that a closed one mirrors: prime(x) -> 2x. */
export const originOf = (closed: number): number => place('open', children(closed)[0]);

export const announce = (signal: Signal, send: Send = sendHttp): Promise<void[]> =>
  Promise.all(UNITS.filter(u => u.inputs.includes(signal.from)).map(u => send(u.term, 'signal', signal)));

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

interface App {
  post(path: string, handler: (req: { body: { task?: Task } }, res: { sendStatus(code: number): unknown }) => void): unknown;
}

/**
 * Connect a service to its bridges. Does nothing unless SYSTEM6_TERM is set, so
 * System 5 alone behaves as before. Only a closed service accepts reflected work.
 */
export function joinSystem6(app: App, service: BaseService, term = Number(process.env.SYSTEM6_TERM), send: Send = sendHttp): void {
  if (!term) return;
  const run = service.process.bind(service);

  // Not message.id: some services number requests by the millisecond, so two can share one
  const perform = async (message: ServiceMessage, id: string) => {
    const task: Task = { id, message: JSON.parse(JSON.stringify(message)) };
    const response = await run(message);
    if (response && !READS.test(message.type) && !failed(response.payload)) {
      void announce({ from: term, task, result: response.payload }, send);
    }
    return response;
  };
  service.process = message => perform(message, createServiceId());

  if (unitFor(term).copy !== 'closed') return;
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
