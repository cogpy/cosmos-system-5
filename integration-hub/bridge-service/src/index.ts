import express from 'express';
import dotenv from 'dotenv';
import { ServiceConfig, createMessage, crosses, perspective, serve, unitFor } from '@cosmos/cognitive-core-shared-libraries';
import { BridgeService } from './bridge-service';

dotenv.config();

const unit = unitFor(Number(process.env.SYSTEM6_TERM));
if (unit.inputs.length === 0) throw new RangeError(`Term ${unit.term} is a service, not a bridge`);

const config: ServiceConfig = {
  port: parseInt(process.env.PORT || String(unit.port)),
  serviceName: unit.host,
  triadType: 'bridge',
  serviceType: unit.type,
  environment: (process.env.NODE_ENV as ServiceConfig['environment']) || 'development'
};

const view = perspective();
const bridge = new BridgeService(config, unit, parseInt(process.env.PROBE_INTERVAL_MS || '0'));

const app = express();
app.use(express.json({ limit: '5mb' })); // a join carries the results of everything below it

const handle = (type: string): express.RequestHandler => async (req, res) => {
  try {
    const response = await bridge.process(createMessage(type, req.body, 'api-gateway', config.serviceName));
    res.json(response?.payload);
  } catch (error) {
    if (error instanceof RangeError) return res.status(400).json({ error: error.message });
    res.status(500).json({ error: 'Internal server error' });
  }
};

app.get('/health', (req, res) => res.json(bridge.getHealth()));
app.get('/info', (req, res) => res.json({
  serviceName: config.serviceName,
  serviceType: config.serviceType,
  term: unit.term,
  ...unit.title,
  label: unit.label?.code ?? null,
  host: view.self,
  copy: unit.copy ?? `joins the open copy of ${view.peer} and the closed copy of ${view.self}`,
  inputs: unit.inputs.map(unitFor).map(u => ({
    term: u.term, code: u.title.code, type: u.type, label: u.label?.code ?? null, copy: u.copy, host: crosses(u, unit) ? view.peer : view.self
  })),
  endpoints: ['GET /health', 'GET /info', 'GET /state', 'POST /signal', 'POST /reflect']
}));
app.get('/state', handle('GET_STATE'));
app.post('/signal', handle('SIGNAL'));
app.post('/reflect', handle('REFLECT'));

const stop = async () => {
  await bridge.shutdown();
  process.exit(0);
};
process.on('SIGTERM', stop);
process.on('SIGINT', stop);

serve(app, view.self, unit.term);
bridge.initialize().then(() => app.listen(config.port, () => {
  console.log(`Bridge ${unit.term} running on port ${config.port}, joining ${unit.inputs.join(', ')}`);
}));
