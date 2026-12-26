import { Host } from '@cosmos/cognitive-core-shared-libraries';
import { createFileServer } from './ninep';
import { systemTree } from './tree';

// 9P has no passwords here, so listen only on this machine unless told otherwise
const address = process.env.FILES_ADDRESS || '127.0.0.1';
const port = parseInt(process.env.PORT || '5640');
const hosts = (process.env.SYSTEM6_HOSTS || 'a').split(' ') as Host[];

const server = createFileServer(systemTree(hosts));
server.on('error', error => {
  console.error(`File server: ${error.message}`);
  process.exit(1);
});
server.listen(port, address, () => console.log(`System 6 file tree on ${address}:${port} (9P2000)`));

for (const signal of ['SIGINT', 'SIGTERM'] as const) process.on(signal, () => process.exit(0));
