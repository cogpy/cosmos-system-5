import { STAGES, clockFace, hasTurn, positions, stageAt, stageLength, untilTurn } from '../src/clock';
import { Label, UNITS } from '../src/system6';

const ALL = Array.from({ length: STAGES }, (_, i) => i + 1);
const row = (set: string) => ALL.map(s => positions(s).find(p => p.set === set)!);
const label = (code: string): Label => ({ code, name: '' });
const turns = (code: string) => [1, 2, 3, 4].filter(s => hasTurn(label(code), s));

describe("Campbell's twelve stages", () => {
  test.each([
    ['I', '857142857142', 'EEEEEEERRRRR'],
    ['II', '714285714285', 'RRRREEEEEEER'],
    ['III', '428571428571', 'EEERRRRREEEE']
  ])('set %s is as printed in Fig. 33', (set, terms, modes) => {
    expect(row(set).map(p => p.term).join('')).toBe(terms);
    expect(row(set).map(p => p.mode).join('')).toBe(modes);
  });

  test('the universal sets repeat every four stages, with X expressive at stage 4', () => {
    expect(row('O').map(p => `${p.term}${p.mode}`)).toEqual(['9E', '9E', '8R', '8R', '9E', '9E', '8R', '8R', '9E', '9E', '8R', '8R']);
    expect(row('X').map(p => p.term)).toEqual([3, 6, 6, 2, 3, 6, 6, 2, 3, 6, 6, 2]);
    expect(positions(4)[1]).toEqual({ set: 'X', term: 2, mode: 'E' });
  });

  test('the particular sets fill Emptiness and Form in turn', () => {
    for (const s of ALL) {
      expect(positions(s).slice(2).map(p => p.term).sort()).toEqual(s % 2 ? [4, 7, 8] : [1, 2, 5]);
    }
  });
});

describe('turns', () => {
  test('every service has a turn within four stages', () => {
    for (const u of UNITS.filter(x => x.inputs.length === 0)) {
      expect([1, 2, 3, 4].some(s => hasTurn(u.label!, s))).toBe(true);
    }
  });

  test('open and closed copies of a particular term take different turns', () => {
    expect([turns('1S'), turns('1O')]).toEqual([[4], [2]]);
    expect([turns('4S'), turns('4O')]).toEqual([[1], [3]]);
    expect([turns('5S'), turns('5O')]).toEqual([[2], [4]]);
    expect([turns('7S'), turns('7O')]).toEqual([[3], [1]]);
    // 2 and 8 also stand in the universal sets, and meet their other half there
    expect([turns('2S'), turns('2O')]).toEqual([[2, 4], [4]]);
    expect([turns('8S'), turns('8O')]).toEqual([[1, 3], [3, 4]]);
  });

  test('both copies of a universal term move together', () => {
    expect([turns('3S'), turns('6S'), turns('9S')]).toEqual([[1], [2, 3], [1, 2]]);
    expect([turns('3O'), turns('6O'), turns('9O')]).toEqual([[1], [2, 3], [1, 2]]);
  });
});

describe('time', () => {
  test('stages count from the epoch and wrap after twelve', () => {
    expect([0, 999, 1000, 11999, 12000].map(t => stageAt(t, 1000))).toEqual([1, 1, 2, 12, 1]);
  });

  test('a wait ends exactly when the turn begins', () => {
    expect(untilTurn(label('4S'), 500, 1000)).toBe(0);
    expect(untilTurn(label('1S'), 500, 1000)).toBe(2500);
    expect(untilTurn(label('X1'), 500, 1000)).toBe(0);
    for (const u of UNITS.filter(x => x.inputs.length === 0)) {
      for (let now = 0; now < 12000; now += 130) {
        const wait = untilTurn(u.label!, now, 1000);
        expect(wait).toBeLessThan(4000);
        expect(hasTurn(u.label!, stageAt(now + wait, 1000))).toBe(true);
      }
    }
  });

  test('is off unless a stage length is set', () => {
    expect([{}, { CLOCK_STAGE_MS: '1000' }, { CLOCK_STAGE_MS: 'x' }].map(e => stageLength(e))).toEqual([0, 1000, 0]);
  });

  test('the face shows whose turn it is', () => {
    const face = clockFace(3000, 1000);
    expect(face).toMatchObject({ stage: 4, cycle: 1 });
    expect(face.turn.sort()).toEqual(['autonomic-director', 'monitoring', 'sensory', 'somatic-development', 'somatic-processing']);
  });
});
