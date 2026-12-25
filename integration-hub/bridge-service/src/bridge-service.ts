import { BaseService, ServiceConfig, ServiceHealth, ServiceMessage, createMessage } from '@cosmos/cognitive-core-shared-libraries';

export interface Peer {
  term: number;
  url: string;
}

export interface Join {
  cycle: number;
  timestamp: Date;
  /** One payload per input term. */
  inputs: Record<number, unknown>;
}

const SYNC_TIMEOUT_MS = 3000;

/**
 * A root with no leaf of its own: it holds nothing until every branch has
 * arrived. Each input fills one slot, the bridge fires when all slots are full,
 * and then it empties for the next cycle.
 */
export class BridgeService extends BaseService {
  private readonly slots = new Map<number, unknown>();
  private readonly reachable = new Map<number, boolean>();
  private cycle = 0;
  private lastJoin: Join | null = null;
  private timer?: NodeJS.Timeout;

  constructor(config: ServiceConfig, private readonly peers: Peer[], private readonly syncIntervalMs = 0) {
    super(config);
  }

  async initialize(): Promise<void> {
    if (this.syncIntervalMs > 0) {
      this.timer = setInterval(() => void this.sync(), this.syncIntervalMs).unref();
    }
    this.log('info', 'Bridge ready', { inputs: this.peers.map(p => p.term) });
  }

  async shutdown(): Promise<void> {
    clearInterval(this.timer);
    this.slots.clear();
  }

  async process(message: ServiceMessage): Promise<ServiceMessage | null> {
    switch (message.type) {
      case 'SIGNAL':
        return this.reply('SIGNAL_RECEIVED', this.receive(message.payload?.from, message.payload?.payload));
      case 'SYNC':
        return this.reply('SYNCED', await this.sync());
      case 'GET_STATE':
        return this.reply('STATE', this.state());
      default:
        this.log('warn', 'Unknown message type', { type: message.type });
        return null;
    }
  }

  /** Fill one slot. A repeat before the bridge fires replaces the earlier value. */
  receive(from: number, payload: unknown = null) {
    if (!this.peers.some(p => p.term === from)) {
      throw new RangeError(`${this.config.serviceType} does not join term ${from}`);
    }
    this.slots.set(from, payload);
    const fired = this.slots.size === this.peers.length;
    if (fired) {
      this.lastJoin = { cycle: ++this.cycle, timestamp: new Date(), inputs: Object.fromEntries(this.slots) };
      this.slots.clear();
    }
    return { fired, ...this.state() };
  }

  /** Collect every input's health as its signal. Fires only if all of them answer. */
  async sync() {
    const before = this.cycle;
    await Promise.all(this.peers.map(async ({ term, url }) => {
      try {
        const response = await fetch(`${url}/health`, { signal: AbortSignal.timeout(SYNC_TIMEOUT_MS) });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const health = await response.json();
        this.reachable.set(term, true);
        this.receive(term, health);
      } catch (error) {
        this.reachable.set(term, false);
        this.log('warn', 'Input did not answer', { term, url, error: String(error) });
      }
    }));
    return { fired: this.cycle > before, ...this.state() };
  }

  state() {
    return {
      bridge: this.config.serviceType,
      cycle: this.cycle,
      waitingFor: this.peers.map(p => p.term).filter(t => !this.slots.has(t)),
      lastJoin: this.lastJoin
    };
  }

  /** Degraded while any input failed to answer the last sync. */
  getHealth(): ServiceHealth {
    const dependencies = Object.fromEntries(this.reachable);
    const status = Object.values(dependencies).every(Boolean) ? 'healthy' : 'degraded';
    return { ...super.getHealth(), status, dependencies };
  }

  private reply(type: string, payload: unknown): ServiceMessage {
    return createMessage(type, payload, this.config.serviceName);
  }
}
