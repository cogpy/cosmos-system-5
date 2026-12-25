import {
  BaseService, Host, Recent, Send, ServiceConfig, ServiceHealth, ServiceMessage, Signal, Task, Unit,
  announce, ask, createMessage, createServiceId, crosses, originOf, perspective, sendHttp, twinOf, unitFor
} from '@cosmos/cognitive-core-shared-libraries';

export interface Join {
  cycle: number;
  timestamp: Date;
  /** One result per input term. */
  inputs: Record<number, unknown>;
}

const PROBE_TIMEOUT_MS = 3000;
const answers = (host: Host, term: number): Promise<boolean> =>
  ask(host, term, 'GET', '/health', undefined, PROBE_TIMEOUT_MS).then(status => status === 200, () => false);

const key = (term: number, task: Task) => `${term}:${task.id}`;

/**
 * A root with no leaf of its own: it holds nothing until every branch has
 * arrived, then fires once and starts over. What counts as "arrived" depends on
 * where the bridge stands:
 *
 *   between the copies  every open input is matched by its closed twin's result
 *                       for the same task; the bridge reflects the task to get it
 *   inside open         every input has done some work
 *   inside closed       every part of a task reflected from its open twin is done
 *
 * Between the copies, "open" is the peer's open copy and "closed" is this host's
 * own, so with two hosts a join holds what the other did beside this host's model
 * of it.
 */
export class BridgeService extends BaseService {
  /** Results by term and task, kept because a twin's result may arrive first. */
  private readonly signals = new Recent<Signal>();
  /** Inputs satisfied so far, by open term (or own term inside the open copy). */
  private readonly ready = new Map<number, Signal[]>();
  /** Inside closed: tasks being repeated, and those already finished. */
  private readonly repeating = new Recent<Task>();
  private readonly finished = new Recent<true>();
  private readonly reachable = new Map<number, boolean>();
  private cycle = 0;
  private lastJoin: Join | null = null;
  private timer?: NodeJS.Timeout;

  constructor(
    config: ServiceConfig,
    private readonly unit: Unit,
    private readonly probeIntervalMs = 0,
    private readonly send: Send = sendHttp,
    private readonly view = perspective(),
    private readonly isUp = answers
  ) {
    super(config);
  }

  async initialize(): Promise<void> {
    if (this.probeIntervalMs > 0) {
      void this.probe();
      this.timer = setInterval(() => void this.probe(), this.probeIntervalMs).unref();
    }
    this.log('info', 'Bridge ready', { inputs: this.unit.inputs });
  }

  async shutdown(): Promise<void> {
    clearInterval(this.timer);
  }

  async process(message: ServiceMessage): Promise<ServiceMessage | null> {
    switch (message.type) {
      case 'SIGNAL':
        return this.reply('SIGNAL_RECEIVED', this.receive(message.payload));
      case 'REFLECT':
        return this.reply('REFLECTING', this.reflect(message.payload?.task));
      case 'GET_STATE':
        return this.reply('STATE', this.state());
      default:
        this.log('warn', 'Unknown message type', { type: message.type });
        return null;
    }
  }

  receive(signal: Signal) {
    const { from, task } = signal;
    if (!this.unit.inputs.includes(from)) throw new RangeError(`${this.unit.type} does not join term ${from}`);
    if (!task?.id) throw new RangeError('A signal needs a task with an id');
    this.signals.set(key(from, task), signal);
    const before = this.cycle;

    if (this.unit.copy === 'open') this.collect(from, [signal]);
    else if (this.unit.copy === 'closed') this.finishRepeats();
    else this.match(signal);

    return { fired: this.cycle > before, ...this.state() };
  }

  /** Inside closed: repeat what the open twin joined, one part per input. */
  reflect(task?: Task) {
    if (this.unit.copy !== 'closed') throw new RangeError(`${this.unit.type} is not in the closed copy`);
    if (!task?.id || !this.unit.inputs.every(t => task.parts?.[originOf(t)])) {
      throw new RangeError('A reflected task needs one part per input');
    }
    if (!this.repeating.has(task.id) && !this.finished.has(task.id)) {
      this.repeating.set(task.id, task);
      for (const t of this.unit.inputs) void this.send(this.view.self, t, 'reflect', { task: this.partFor(task, t) });
      this.finishRepeats(); // the inputs may have done this work already
    }
    return this.state();
  }

  /** Between the copies: pair an open result with its twin's, asking for it if needed. */
  private match(signal: Signal): void {
    const isOpen = unitFor(signal.from).copy === 'open';
    const open = isOpen ? signal.from : originOf(signal.from);
    if (isOpen) void this.send(this.view.self, twinOf(open), 'reflect', { task: signal.task });

    const pair = [open, twinOf(open)].map(t => this.signals.get(key(t, signal.task)));
    if (pair.every((s): s is Signal => s !== undefined)) this.collect(open, pair);
  }

  private collect(term: number, signals: Signal[]): void {
    this.ready.set(term, signals);
    if (this.ready.size < this.openInputs().length) return;
    const all = [...this.ready.values()].flat();
    this.ready.clear();
    this.fire(all, { id: createServiceId(), parts: Object.fromEntries(all.map(s => [s.from, s.task])) });
  }

  private finishRepeats(): void {
    for (const task of [...this.repeating.values()]) {
      const parts = this.unit.inputs.map(t => this.signals.get(key(t, this.partFor(task, t))));
      if (!parts.every((s): s is Signal => s !== undefined)) continue;
      this.repeating.delete(task.id);
      this.finished.set(task.id, true);
      this.fire(parts, task);
    }
  }

  private fire(signals: Signal[], task: Task): void {
    const inputs = Object.fromEntries(signals.map(s => [s.from, s.result]));
    this.lastJoin = { cycle: ++this.cycle, timestamp: new Date(), inputs };
    void announce({ from: this.unit.term, task, result: inputs }, this.send, this.view);
  }

  private partFor = (task: Task, closed: number): Task => (task.parts as Record<number, Task>)[originOf(closed)];

  private openInputs = (): number[] => this.unit.inputs.filter(t => unitFor(t).copy === 'open');

  state() {
    return {
      bridge: this.unit.type,
      cycle: this.cycle,
      /** Open inputs still to complete; inside closed, tasks still being repeated. */
      waitingFor: this.unit.copy === 'closed' ? [...this.repeating.keys()] : this.openInputs().filter(t => !this.ready.has(t)),
      lastJoin: this.lastJoin
    };
  }

  /** Check that every input is up. Only affects health, never fires the bridge. */
  async probe(): Promise<void> {
    await Promise.all(this.unit.inputs.map(async term => {
      const host = crosses(unitFor(term), this.unit) ? this.view.peer : this.view.self;
      const ok = await this.isUp(host, term);
      if (!ok && this.reachable.get(term) !== false) this.log('warn', 'Input is not answering', { term });
      this.reachable.set(term, ok);
    }));
  }

  /** Degraded while any input failed to answer the last probe. */
  getHealth(): ServiceHealth {
    const dependencies = Object.fromEntries(this.reachable);
    const status = Object.values(dependencies).every(Boolean) ? 'healthy' : 'degraded';
    return { ...super.getHealth(), status, dependencies };
  }

  private reply(type: string, payload: unknown): ServiceMessage {
    return createMessage(type, payload, this.config.serviceName);
  }
}
