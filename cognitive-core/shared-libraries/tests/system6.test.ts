import { UNITS, children, graft, inputsOf, kindOf, labelOf, nameOf, place, prime, prune, terms, titleOf, unitFor } from '../src/system6';

const ofKind = (system: number, kind: string) => terms(system).filter(m => kindOf(m) === kind);

describe('trees as Matula numbers', () => {
  test('systems count rooted trees (A000081)', () => {
    expect([0, 1, 2, 3, 4, 5, 6, 7].map(n => terms(n).length)).toEqual([1, 1, 2, 4, 9, 20, 48, 115]);
  });

  test('children multiply back to the number', () => {
    for (const m of terms(6)) expect(children(m).reduce((n, c) => n * prime(c), 1)).toBe(m);
  });

  test('pruning undoes grafting', () => {
    for (const m of terms(5)) for (const g of graft(m)) expect(prune(g)).toContain(m);
    for (const m of terms(6)) for (const p of prune(m)) expect(graft(p)).toContain(m);
  });

  test.each([[5, 9, 2], [6, 20, 8], [7, 48, 19]])('System %i is two copies of %i plus %i bridges', (n, copy, bridges) => {
    const sorted = (xs: number[]) => xs.sort((a, b) => a - b);
    expect(ofKind(n, 'open')).toEqual(sorted(terms(n - 1).map(m => place('open', m))));
    expect(ofKind(n, 'closed')).toEqual(sorted(terms(n - 1).map(m => place('closed', m))));
    expect(ofKind(n, 'open')).toHaveLength(copy);
    expect(ofKind(n, 'bridge')).toHaveLength(bridges);
  });

  test('the bridges are the odd composites', () => {
    expect(ofKind(5, 'bridge')).toEqual([15, 21]);
    expect(ofKind(6, 'bridge')).toEqual([25, 27, 33, 35, 39, 49, 51, 57]);
  });
});

describe('deployment', () => {
  test('the units are exactly the 48 terms: 36 services and 12 bridges', () => {
    expect(UNITS.map(u => u.term)).toEqual(terms(6));
    expect(UNITS.filter(u => u.inputs.length === 0)).toHaveLength(36);
    expect(UNITS.filter(u => u.inputs.length > 0)).toHaveLength(12);
    expect(new Set(UNITS.map(u => u.host)).size).toBe(48);
  });

  test('each copy holds all 18 services', () => {
    for (const copy of ['open', 'closed']) {
      const paths = UNITS.filter(u => u.copy === copy && u.inputs.length === 0).map(u => u.path);
      expect(new Set(paths).size).toBe(18);
    }
  });

  test('the 8 bridges join both copies evenly; inner bridges stay inside theirs', () => {
    for (const u of UNITS.filter(x => x.inputs.length > 0)) {
      const copies = u.inputs.map(t => unitFor(t).copy);
      if (u.copy) expect(new Set(copies)).toEqual(new Set([u.copy]));
      else expect(copies.filter(c => c === 'open')).toHaveLength(copies.length / 2);
    }
    expect(inputsOf(27)).toEqual([36, 61]);
  });

  test('three triads of six are two enneagrams of nine', () => {
    const codes = (triad: string) => UNITS
      .filter(u => u.copy === 'open' && u.path.startsWith(triad))
      .map(u => [Number(u.type.split('-')[1]), u.label!.code] as const)
      .sort(([a], [b]) => a - b);
    expect(codes('somatic').map(([n, code]) => code === `${n}O`)).toEqual(Array(6).fill(true));
    expect(codes('autonomic').map(([n, code]) => code === `${n}S`)).toEqual(Array(6).fill(true));
    expect(codes('cerebral')).toEqual([[1, '9O'], [2, '3S'], [4, '6O'], [5, '6S'], [7, '3O'], [8, '9S']]);
  });

  test('host b has 48 names of its own', () => {
    expect(new Set(UNITS.flatMap(u => [nameOf(u, 'a'), nameOf(u, 'b')])).size).toBe(96);
  });

  test("each copy carries Campbell's 20 System 5 labels, and the two copies agree", () => {
    const codes = (copy: string) => UNITS.filter(u => u.copy === copy).map(u => u.label!.code).sort();
    const expected = [1, 2, 3, 4, 5, 6, 7, 8, 9].flatMap(n => [`${n}O`, `${n}S`]).concat('X1', 'X2').sort();
    expect(codes('open')).toEqual(expected);
    expect(codes('closed')).toEqual(expected);
    for (const m of terms(5)) {
      expect(unitFor(place('open', m)).label).toEqual(unitFor(place('closed', m)).label);
    }
  });

  test('labels match his figures', () => {
    // Discretion is the chain, Marketing the star, Transference the only bridge of System 4
    expect(labelOf(prime(11))).toEqual({ code: '9O', name: 'Discretion' });
    expect(labelOf(2 * 16)).toEqual({ code: '1S', name: 'Marketing' });
    expect(terms(4).filter(m => kindOf(m) === 'bridge').map(m => labelOf(2 * m).code)).toEqual(['3S']);
    expect(() => labelOf(12)).toThrow(RangeError);
  });

  test('every unit has a System 6 code of its own, which agrees with its kind and label', () => {
    expect(new Set(UNITS.map(u => u.title.code)).size).toBe(48);
    expect(unitFor(35).title.code).toBe('6T4-2-2');
    for (const { term, title, label, inputs } of UNITS) {
      const [, first, , last] = title.code.match(/^6T(\d)-(\d)-(\d)$/)!.map(Number);
      expect(last === 1).toBe(kindOf(term) === 'closed'); // Form(6) round everything
      // 2S is the exception: Campbell drew that nesting as T1-2
      if (label && inputs.length === 0) expect(first).toBe(label.code === '2S' ? 1 : Number(label.code[0]));
    }
  });

  test('rejects numbers outside System 6', () => {
    expect(() => unitFor(9)).toThrow(RangeError);
    expect(() => titleOf(9)).toThrow(RangeError);
  });
});
