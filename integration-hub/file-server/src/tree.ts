import {
  Host, Place, Unit, children, clockFace, gatewayView, kindOf, nameOf, read, stageLength, unitFor, viewOf
} from '@cosmos/cognitive-core-shared-libraries';
import { Dir, File, Node } from './ninep';

/**
 * A running System 6 as files:
 *
 *   clock                 the stage, the five sets, and whose turn it is
 *   <host>/<term>/about        what the unit is
 *   <host>/<term>/neighbours   what it can reach, one per line
 *   <host>/<term>/health       asked of the unit when opened
 *   <host>/<term>/state        bridges only, asked when opened
 *   <host>/<term>/shape/...    the term itself, as nested directories
 *
 * Only what the gateway may see is here, so the closed copy is not.
 */

export type Ask = (host: Host, term: number, route: string) => Promise<unknown>;

const TIMEOUT_MS = 2000;
export const askUnit: Ask = (host, term, route) => read(host, term, route, TIMEOUT_MS);

const lines = (...rows: string[]) => rows.map(row => `${row}\n`).join('');
const json = (value: unknown) => `${JSON.stringify(value, null, 2)}\n`;

/**
 * A rooted tree as directories, a leaf being an empty one. Listing the top shows
 * the kind: open has an empty directory, closed has exactly one directory, and a
 * bridge has several, none empty. Each name is the subtree's own Matula number.
 */
export function shape(name: string, term: number): Dir {
  const seen = new Map<number, number>();
  return {
    name,
    children: children(term).map(c => {
      const copies = (seen.get(c) ?? 0) + 1;
      seen.set(c, copies);
      return shape(copies === 1 ? String(c) : `${c}.${copies}`, c);
    })
  };
}

const describe = (unit: Unit, host: Host) => lines(
  `term ${unit.term}`,
  `kind ${kindOf(unit.term)}`,
  `copy ${unit.copy ?? 'none, joins open and closed'}`,
  `code ${unit.title.code}`,
  `name ${unit.title.name}`,
  `label ${unit.label ? `${unit.label.code} ${unit.label.name}` : 'none, joins the two copies'}`,
  `runs ${nameOf(unit, host)} ${unit.type}`
);

const listing = (places: Place[]) => lines(...places.map(p => {
  const unit = unitFor(p.term);
  return [`${p.host}/${p.term}`, unit.title.code, unit.label?.code ?? '-', nameOf(unit, p.host)].join(' ');
}));

function unitDir(unit: Unit, host: Host, peer: Host, ask: Ask): Dir {
  const live = (name: string): File => ({
    name,
    read: () => ask(host, unit.term, `/${name}`).then(json, () => { throw new Error('the unit does not answer'); })
  });
  const files: Node[] = [
    { name: 'about', read: () => describe(unit, host) },
    { name: 'neighbours', read: () => listing(viewOf(unit, host, peer).slice(1)) },
    live('health'),
    ...(unit.inputs.length > 0 ? [live('state')] : []),
    shape('shape', unit.term)
  ];
  return { name: String(unit.term), children: files };
}

export function systemTree(hosts: Host[], ask: Ask = askUnit, stageMs = stageLength()): Dir {
  return {
    name: '',
    children: [
      { name: 'clock', read: () => (stageMs ? json(clockFace(Date.now(), stageMs)) : 'off\n') },
      ...hosts.map((host): Dir => ({
        name: host,
        children: gatewayView(host).map(p => unitDir(unitFor(p.term), host, hosts.find(h => h !== host) ?? host, ask))
      }))
    ]
  };
}
