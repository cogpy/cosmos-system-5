/**
 * System 6 = two System 5s, one open and one closed, plus the bridges between them.
 *
 * Every term is a rooted tree, named by its Matula number: a leaf is 1, and a
 * root whose children are a, b, c is prime(a) * prime(b) * prime(c). Three facts
 * about the tree become facts about the number:
 *
 *   open    root has a leaf child       <=>  even
 *   closed  root has exactly one child  <=>  prime
 *   bridge  neither                     <=>  odd composite
 *
 * So the open copy of System 5 is x -> 2x, the closed copy is x -> prime(x), and
 *
 *   48 = 20 even + 20 prime + 8 odd composite (25 27 33 35 39 49 51 57)
 *
 * The same split one level down is 20 = 9 + 9 + 2: the 18 services, and the two
 * bridges (15 and 21) that System 5 had no service for.
 */

import { TITLES } from './system6-terms';

export type Kind = 'open' | 'closed' | 'bridge';
export type Copy = 'open' | 'closed';

// --- numbers as trees --------------------------------------------------------

const PRIMES = [2];

/** The n-th prime, counting from prime(1) = 2. */
export function prime(n: number): number {
  for (let c = PRIMES[PRIMES.length - 1] + 1; PRIMES.length < n; c++) {
    if (PRIMES.every(p => c % p !== 0)) PRIMES.push(c);
  }
  return PRIMES[n - 1];
}

/** Matula numbers of the root's children, smallest first. */
export function children(m: number): number[] {
  const out: number[] = [];
  for (let n = 1; m > 1; n++) {
    for (; m % prime(n) === 0; m /= prime(n)) out.push(n);
  }
  return out;
}

const unique = (xs: number[]): number[] => [...new Set(xs)].sort((a, b) => a - b);

/** Every tree made by adding one leaf anywhere. */
export const graft = (m: number): number[] =>
  unique([2 * m, ...children(m).flatMap(c => graft(c).map(g => (m / prime(c)) * prime(g)))]);

/** Every tree made by removing one leaf: the shapes directly inside this one. */
export const prune = (m: number): number[] =>
  unique(children(m).flatMap(c =>
    c === 1 ? [m / 2] : prune(c).map(p => (m / prime(c)) * prime(p))));

/** The terms of System n: rooted trees with n + 1 nodes. */
export const terms = (system: number): number[] =>
  system === 0 ? [1] : unique(terms(system - 1).flatMap(graft));

export const kindOf = (m: number): Kind =>
  m % 2 === 0 ? 'open' : children(m).length === 1 ? 'closed' : 'bridge';

export const place = (copy: Copy, m: number): number => (copy === 'open' ? 2 * m : prime(m));

/** A bridge joins every shape directly inside it, as held by both copies. */
export const inputsOf = (bridge: number): number[] =>
  unique(prune(bridge).flatMap(m => [place('open', m), place('closed', m)]));

// --- Campbell's numbering -----------------------------------------------------

/** Campbell's number and name for each System 4 term (Fisherman's Guide, Figs. 34 to 46). */
const SYSTEM4: ReadonlyMap<number, { number: number; name: string }> = new Map([
  [16, { number: 1, name: 'Marketing' }],
  [12, { number: 2, name: 'Creation of Idea' }],
  [9, { number: 3, name: 'Transference of Idea' }],
  [14, { number: 4, name: 'Mental Work' }],
  [10, { number: 5, name: 'Physical Work' }],
  [19, { number: 6, name: 'Independent Creation' }],
  [17, { number: 7, name: 'Treasury' }],
  [13, { number: 8, name: 'Sales' }],
  [11, { number: 9, name: 'Discretion' }]
]);

/** The System 4 term with Campbell's number. */
const system4Term = (number: number): number => {
  const found = [...SYSTEM4].find(([, term]) => term.number === number);
  if (!found) throw new RangeError(`System 4 has no term ${number}`);
  return found[0];
};

export interface Label {
  /** A label such as 3S: the open copy of System 4 term 3. 3O is its closed copy, X1 and X2 the bridges. */
  code: string;
  name: string;
}

/** Campbell's label for a System 5 term. */
export function labelOf(term: number): Label {
  if (kindOf(term) === 'bridge') return { code: term === 21 ? 'X1' : 'X2', name: 'Bridge' };
  const open = kindOf(term) === 'open';
  const source = SYSTEM4.get(open ? term / 2 : children(term)[0]);
  if (!source) throw new RangeError(`${term} is not a System 5 term`);
  return { code: `${source.number}${open ? 'S' : 'O'}`, name: source.name };
}

// --- terms as running services -----------------------------------------------

export interface Unit {
  /** System 6 term, unique across the deployment. */
  term: number;
  /** Which System 5 it belongs to; null for the 8 that join the two. */
  copy: Copy | null;
  host: string;
  port: number;
  /** Source directory, relative to the repository root. */
  path: string;
  /** Service type such as T-7, or B-<term> for a bridge. */
  type: string;
  /** For bridges, the terms it joins. Empty for services. */
  inputs: number[];
  /**
   * Campbell's label for the System 5 term this unit runs; null for the 8 that
   * join the two copies. Its number is the service's own, except in the cerebral
   * triad, which runs the universal terms 3, 6 and 9.
   */
  label: Label | null;
  /** The code and name of the System 6 term itself, such as 6T4-2-2. */
  title: Label;
}

type Triad = 'cerebral' | 'somatic' | 'autonomic';
type ServiceNumber = 1 | 2 | 4 | 5 | 7 | 8;

const TYPES: Record<ServiceNumber, string> = { 1: 'M-1', 2: 'PD-2', 4: 'O-4', 5: 'P-5', 7: 'T-7', 8: 'S-8' };

/** The universal term of each dimension: potential [2-7], commitment [5-4], performance [8-1]. */
const UNIVERSAL: Record<ServiceNumber, 3 | 6 | 9> = { 2: 3, 7: 3, 5: 6, 4: 6, 8: 9, 1: 9 };

/**
 * The System 5 term a service runs. Three triads of six are two enneagrams of nine:
 *
 *   somatic u    ->  uO   the closed enneagram
 *   autonomic u  ->  uS   the open enneagram
 *   cerebral u   ->  the universal terms 3, 6, 9 of both
 *
 * Each number occurs in all three triads but only twice in System 5, so two triads
 * can keep their numbers and the third takes what is left. Campbell ties System 5 to
 * the somatic and autonomic systems; giving the rest to the cerebral triad, and its
 * 2, 5, 8 the open copy, are this project's choices.
 */
function termOf(triad: Triad, number: ServiceNumber): number {
  const pole: Copy = triad === 'somatic' ? 'closed' : triad === 'autonomic' || number % 3 === 2 ? 'open' : 'closed';
  return place(pole, system4Term(triad === 'cerebral' ? UNIVERSAL[number] : number));
}

const SERVICES: ReadonlyArray<[Triad, ServiceNumber, host: string, port: number, path: string]> = [
  ['cerebral', 2, 'processing-director', 3002, 'cerebral-triad/processing-director'],
  ['cerebral', 7, 'thought-service', 3001, 'cerebral-triad/thought-service'],
  ['cerebral', 5, 'cerebral-processing', 3003, 'cerebral-triad/processing-service'],
  ['cerebral', 4, 'cerebral-output', 3004, 'cerebral-triad/output-service'],
  ['cerebral', 8, 'cerebral-sales', 3005, 'cerebral-triad/sales-service'],
  ['cerebral', 1, 'cerebral-market', 3006, 'cerebral-triad/market-service'],
  ['somatic', 2, 'somatic-development', 3015, 'somatic-triad/development-service'],
  ['somatic', 7, 'somatic-treasury', 3016, 'somatic-triad/treasury-service'],
  ['somatic', 5, 'somatic-processing', 3013, 'somatic-triad/processing-service'],
  ['somatic', 4, 'somatic-output', 3014, 'somatic-triad/output-service'],
  ['somatic', 8, 'sensory', 3012, 'somatic-triad/sensory-service'],
  ['somatic', 1, 'motor-control', 3011, 'somatic-triad/motor-control-service'],
  ['autonomic', 2, 'autonomic-director', 3023, 'autonomic-triad/process-director'],
  ['autonomic', 7, 'trigger', 3025, 'autonomic-triad/trigger-service'],
  ['autonomic', 5, 'autonomic-processing', 3024, 'autonomic-triad/processing-service'],
  ['autonomic', 4, 'autonomic-organization', 3026, 'autonomic-triad/organization-service'],
  ['autonomic', 8, 'state-management', 3022, 'autonomic-triad/state-management-service'],
  ['autonomic', 1, 'monitoring', 3021, 'autonomic-triad/monitoring-service'],
];

export const BRIDGE_PORT = 3040;

/** The code and name of a System 6 term. */
export function titleOf(term: number): Label {
  const title = TITLES[term];
  if (!title) throw new RangeError(`${term} is not a System 6 term`);
  return title;
}

const bridge = (term: number, copy: Copy | null, inputs: number[], label: Label | null = null): Unit => ({
  term, copy, inputs, label, title: titleOf(term), type: `B-${term}`, host: `bridge-${term}`, port: BRIDGE_PORT, path: 'integration-hub/bridge-service',
});

/** One complete System 5: 18 services and 2 bridges. */
const system5 = (copy: Copy): Unit[] => [
  ...SERVICES.map(([triad, number, host, port, path]): Unit => {
    const own = termOf(triad, number);
    const term = place(copy, own);
    return {
      term, copy, host: copy === 'open' ? host : `closed-${host}`, port, path,
      type: TYPES[number], inputs: [], label: labelOf(own), title: titleOf(term),
    };
  }),
  ...terms(5).filter(m => kindOf(m) === 'bridge')
    .map(m => bridge(place(copy, m), copy, inputsOf(m).map(x => place(copy, x)), labelOf(m))),
];

/** All 48 running units of System 6, in term order. */
export const UNITS: readonly Unit[] = [
  ...system5('open'),
  ...system5('closed'),
  ...terms(6).filter(m => kindOf(m) === 'bridge').map(m => bridge(m, null, inputsOf(m))),
].sort((a, b) => a.term - b.term);

// --- hosts --------------------------------------------------------------------

/**
 * A host is one complete System 6. Its closed copy mirrors the open copy of its
 * peer: itself when alone, the other host when there are two. The closed copy is
 * then a private model of someone else, driven by what they were seen to do.
 */
export type Host = 'a' | 'b';

export interface Perspective {
  self: Host;
  /** Whose open copy this host mirrors. Mirroring is mutual. */
  peer: Host;
}

/** Container name of a unit. Host a keeps the plain System 5 names. */
export const nameOf = (unit: Unit, host: Host): string => (host === 'a' ? unit.host : `${host}-${unit.host}`);

/**
 * The one link that crosses between hosts: from an open unit to a bridge that
 * joins the two copies. Every other link stays inside its host.
 */
export const crosses = (from: Unit, to: Unit): boolean => from.copy === 'open' && to.copy === null;

export function unitFor(term: number): Unit {
  const unit = UNITS.find(u => u.term === term);
  if (!unit) throw new RangeError(`${term} is not a System 6 term`);
  return unit;
}
