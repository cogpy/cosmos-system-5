import { createServer, Server } from 'http';
import { AddressInfo } from 'net';
import { ServiceConfig, createMessage } from '@cosmos/cognitive-core-shared-libraries';
import { BridgeService } from './bridge-service';

const config: ServiceConfig = { port: 0, serviceName: 'bridge-27', triadType: 'bridge', serviceType: 'B-27', environment: 'test' };
const peers = [{ term: 36, url: 'http://unused' }, { term: 61, url: 'http://unused' }];

describe('BridgeService', () => {
  beforeAll(() => void jest.spyOn(console, 'log').mockImplementation(() => undefined));
  afterAll(() => void jest.restoreAllMocks());

  it('fires only when every input has arrived, then starts a new cycle', () => {
    const bridge = new BridgeService(config, peers);
    expect(bridge.receive(36, 'early')).toMatchObject({ fired: false, cycle: 0, waitingFor: [61] });
    expect(bridge.receive(36, 'open')).toMatchObject({ fired: false, waitingFor: [61] });
    expect(bridge.receive(61, 'closed')).toMatchObject({
      fired: true, cycle: 1, waitingFor: [36, 61], lastJoin: { inputs: { 36: 'open', 61: 'closed' } }
    });
  });

  it('counts a signal with no payload', async () => {
    const bridge = new BridgeService(config, peers);
    await bridge.process(createMessage('SIGNAL', { from: 36 }, 'test'));
    const reply = await bridge.process(createMessage('SIGNAL', { from: 61 }, 'test'));
    expect(reply?.payload.fired).toBe(true);
  });

  it('rejects a term it does not join', () => {
    expect(() => new BridgeService(config, peers).receive(40)).toThrow(RangeError);
  });

  describe('sync', () => {
    let server: Server;
    let url: string;
    beforeAll(done => {
      server = createServer((req, res) => {
        res.setHeader('content-type', 'application/json');
        res.end(JSON.stringify({ status: 'healthy' }));
      }).listen(0, '127.0.0.1', () => {
        url = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
        done();
      });
    });
    afterAll(done => {
      server.closeAllConnections();
      server.close(done);
    });

    it('fires when both copies answer', async () => {
      const bridge = new BridgeService(config, [{ term: 36, url }, { term: 61, url }]);
      expect(await bridge.sync()).toMatchObject({ fired: true, cycle: 1, lastJoin: { inputs: { 61: { status: 'healthy' } } } });
      expect(bridge.getHealth()).toMatchObject({ status: 'healthy', dependencies: { 36: true, 61: true } });
    });

    it('waits and reports degraded when one copy is missing', async () => {
      const bridge = new BridgeService(config, [{ term: 36, url }, { term: 61, url: 'http://127.0.0.1:1' }]);
      expect(await bridge.sync()).toMatchObject({ fired: false, cycle: 0, waitingFor: [61] });
      expect(bridge.getHealth()).toMatchObject({ status: 'degraded', dependencies: { 36: true, 61: false } });
    });
  });
});
