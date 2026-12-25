import { Label, UNITS } from './system6';

/**
 * Campbell's System 4 cycle as a clock for the running system.
 *
 * Five sets of centres move at once. Three particular sets walk the 1/7 cycle
 * 8 5 7 1 4 2, four stages apart; two universal sets, O and X, repeat every four
 * stages. A particular set needs twelve stages: six terms in the expressive mode,
 * then the same six in the regenerative, except that term 8 is always expressive.
 *
 * Source: Fisherman's Guide, Fig. 33 for the particular sets, pp. 215 to 225 for
 * the universal ones. He calls X expressive at stage 4 and gives terms 3 and 6 no
 * mode of their own.
 *
 * In System 5 the open enneagram is the expressive one and the closed enneagram
 * the regenerative one, so autonomic and somatic services take turns.
 */

export type Mode = 'E' | 'R';
export type SetName = 'O' | 'X' | 'I' | 'II' | 'III';

export interface Position {
  set: SetName;
  term: number;
  /** Null where Campbell names no mode. */
  mode: Mode | null;
}

export const STAGES = 12;

const WALK = [8, 5, 7, 1, 4, 2];
const PARTICULAR: Position[] = Array.from({ length: STAGES }, (_, i) =>
  ({ set: 'I', term: WALK[i % 6], mode: i <= 6 ? 'E' : 'R' }));

const O: Array<[number, Mode]> = [[9, 'E'], [9, 'E'], [8, 'R'], [8, 'R']];
const X: Array<[number, Mode | null]> = [[3, null], [6, null], [6, null], [2, 'E']];

/** Where the five sets stand at a stage, counted from 1 to 12. */
export function positions(stage: number): Position[] {
  const i = stage - 1;
  const particular = (set: SetName, ahead: number): Position => ({ ...PARTICULAR[(i + ahead) % STAGES], set });
  return [
    { set: 'O', term: O[i % 4][0], mode: O[i % 4][1] },
    { set: 'X', term: X[i % 4][0], mode: X[i % 4][1] },
    particular('I', 0), particular('II', 8), particular('III', 4)
  ];
}

/** Whether a unit with this label has its turn: S answers to E, O to R, and 3, 6, 9 to either. */
const answers = ({ code }: Label, { term, mode }: Position): boolean =>
  code === `${term}${mode === 'R' ? 'O' : 'S'}` || (term % 3 === 0 && code === `${term}O`);

export const hasTurn = (label: Label, stage: number): boolean => positions(stage).some(p => answers(label, p));

/**
 * The stage at a moment. It is read from the time of day, so every unit on every
 * host agrees without a clock service, as long as their system clocks do.
 */
export const stageAt = (now: number, stageMs: number): number => (Math.floor(now / stageMs) % STAGES) + 1;

/** Milliseconds until the unit's turn; 0 during it, and for the bridges X1 and X2, which have none. */
export function untilTurn(label: Label, now: number, stageMs: number): number {
  for (let ahead = 0; ahead < STAGES; ahead++) {
    if (hasTurn(label, stageAt(now + ahead * stageMs, stageMs))) {
      return ahead === 0 ? 0 : ahead * stageMs - (now % stageMs);
    }
  }
  return 0;
}

/** Stage length from CLOCK_STAGE_MS; 0 means no clock. */
export const stageLength = (env: NodeJS.ProcessEnv = process.env): number => Math.max(0, Number(env.CLOCK_STAGE_MS) || 0);

/** What the clock shows: the five sets, and the services whose turn it is. */
export function clockFace(now: number, stageMs: number) {
  const stage = stageAt(now, stageMs);
  return {
    stage,
    cycle: Math.ceil(stage / 4),
    stageMs,
    sets: positions(stage),
    turn: UNITS.filter(u => u.copy === 'open' && u.inputs.length === 0 && hasTurn(u.label as Label, stage)).map(u => u.host)
  };
}
