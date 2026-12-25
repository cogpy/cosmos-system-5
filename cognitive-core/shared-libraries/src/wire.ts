import * as http from 'http';
import * as path from 'path';
import { Host, UNITS, Unit, crosses, nameOf, unitFor } from './system6';

/**
 * How one unit reaches another. There are two ways to run System 6:
 *
 *   by network    the unit is http://<name>:<port>, as in Docker
 *   by name       the unit is a directory, <SYSTEM6_ROOT>/<host>/<term>, holding a
 *                 socket. A unit can only reach what its own view of that tree
 *                 contains, so what is not mounted has no name and cannot be asked.
 */
export type Address = { hostname: string; port: number } | { socketPath: string };

const SOCKET = 'http';

export const directoryOf = (root: string, host: Host, term: number): string => path.join(root, host, String(term));

export function addressOf(host: Host, term: number, root = process.env.SYSTEM6_ROOT): Address {
  if (root) return { socketPath: path.join(directoryOf(root, host, term), SOCKET) };
  const unit = unitFor(term);
  return { hostname: nameOf(unit, host), port: unit.port };
}

/** Send one request and resolve to its status code. Rejects if there is no answer in time. */
export const ask = (host: Host, term: number, method: 'GET' | 'POST', route: string, body: unknown, timeoutMs: number): Promise<number> =>
  new Promise((resolve, reject) => {
    const request = http.request({
      // A kept-alive connection may be closed by the other side just as a signal is sent
      ...addressOf(host, term), agent: false, method, path: route,
      headers: { 'content-type': 'application/json' }, signal: AbortSignal.timeout(timeoutMs)
    }, response => {
      response.resume();
      response.on('end', () => resolve(response.statusCode ?? 0));
      response.on('error', reject);
    });
    request.on('error', reject);
    request.end(body === undefined ? undefined : JSON.stringify(body));
  });

/** Also answer on the unit's own socket, when running by name. */
export function serve(app: http.RequestListener, host: Host, term: number, root = process.env.SYSTEM6_ROOT): http.Server | undefined {
  if (!root) return undefined;
  return http.createServer(app).listen(path.join(directoryOf(root, host, term), SOCKET));
}

export interface Place {
  host: Host;
  term: number;
}

/**
 * Everything a unit needs to reach: its own directory, the bridges that join it,
 * and, for a bridge, its inputs. Those are its neighbours in the tree of terms.
 */
export function viewOf(unit: Unit, self: Host, peer: Host): Place[] {
  const at = (from: Unit, to: Unit, other: Unit): Place => ({ host: crosses(from, to) ? peer : self, term: other.term });
  return [
    { host: self, term: unit.term },
    ...UNITS.filter(u => u.inputs.includes(unit.term)).map(u => at(unit, u, u)),
    ...unit.inputs.map(unitFor).map(u => at(u, unit, u))
  ];
}

/** The gateway sees the open copy and the bridges between the copies, never the closed copy. */
export const gatewayView = (self: Host): Place[] =>
  UNITS.filter(u => u.copy !== 'closed').map(u => ({ host: self, term: u.term }));
