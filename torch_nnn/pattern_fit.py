"""
How well the seven aspects of Pattern Dynamics fit the seven operations.

    python3 -m torch_nnn.pattern_fit           # the scores
    python3 -m torch_nnn.pattern_fit --page    # docs/SEVEN_OPERATIONS.md

Pattern Dynamics (Tim Winton) has seven aspects and a 7 by 7 chart: the pattern in a cell
is the aspect of its column as shaded by the aspect of its row. `operations.py` has seven
operations and a 7 by 7 table made in the same way. Pair the aspects with the operations
and every pattern lands on a law.

There are 5040 ways to pair them, so a pairing can be tested. Readers were given the laws
in words and the patterns with their published descriptions, both shuffled, with the
operations and the aspects left out. Their answers are in pattern_readings.json.

The readers were language models with an empty context, all the same model, so they are
not independent of each other and may share its habits.
"""

import json
import sys
from itertools import permutations
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from .ngram import cycles, move, profile
from .operations import LAWS, MEANING, OPERATIONS

ASPECTS = ('Source', 'Polarity', 'Structure', 'Exchange', 'Creativity', 'Dynamics', 'Rhythm')
Pairing = Dict[str, str]

# The chart, with its rows and columns put in the order above. PATTERNS[row][column]
_CHART = '''
Void | Masculine/Feminine | Field | Flow | Elegance | Harmony | Resonance
Resource | Concentration/Diffusion | Holon | Balance | Bifurcation | Agency/Communion | Swing
Transformity | Input/Output | Hierarchy | Capture | Adaptation | Synergy | Cadence
Power | Flows/Stores | Network | Trade | Growth | Feedback | Pulse
Autopoiesis | Order/Chaos | Complexity | Uniqueness | Emergence | Spontaneity | Synchronisation
Pattern | Competition/Cooperation | Holarchy | Process | Evolution | System | Enantiodromia
Energy | Expand/Contract | Boundary | Cycle | Seed | Iterate | Repetition
'''
PATTERNS = {row: dict(zip(ASPECTS, line.split(' | '))) for row, line in zip(ASPECTS, _CHART.strip().splitlines())}
PLACE: Dict[str, Tuple[str, str]] = {name: (column, row) for row in ASPECTS for column, name in PATTERNS[row].items()}

# Winton's own order, down the rows and along the columns of the published chart
CHART_ORDER = ('Source', 'Dynamics', 'Creativity', 'Exchange', 'Structure', 'Polarity', 'Rhythm')

PAIRINGS: Dict[str, Pairing] = {
    # existence, distinction, conjunction, disjunction, transition, closure, recursion
    'list': dict(zip(ASPECTS, '1X·+′∘μ')),
    # "PD 49 Table.pdf" in the p49dyn repository: Exchange is implication, Creativity is "or"
    'table': dict(zip(ASPECTS, '1X·′+∘μ')),
    # what every reader of the seven descriptions chose
    'readers': dict(zip(ASPECTS, '1+X·′∘μ')),
}


def pattern_at(p: int, order: Tuple[str, ...] = CHART_ORDER) -> str:
    """The pattern on a point of the 49-point enneagram: its row is where it is, its column where it goes."""
    row, column = move(7, p)
    return PATTERNS[order[row - 1]][order[column - 1]]


def universal(order: Tuple[str, ...] = CHART_ORDER) -> List[str]:
    """The still points: each aspect as shaded by itself. They do not depend on the order."""
    return [pattern_at(7 * k, order) for k in range(1, 8)]


def particular(order: Tuple[str, ...] = CHART_ORDER) -> List[Tuple[Tuple[int, ...], List[str]]]:
    """The seven cycles of the other 42, each with its profile."""
    return [(profile(7, c), [pattern_at(p, order) for p in c]) for c in cycles(7)]


def mirror(aspect: str, order: Tuple[str, ...] = CHART_ORDER) -> str:
    return order[6 - order.index(aspect)]


_DATA = json.loads((Path(__file__).parent / 'pattern_readings.json').read_text(encoding='utf-8'))
READERS_7, READERS_49 = len(_DATA['seven']), len(_DATA['cells']['Void'])


def ratings() -> Dict[str, Dict[str, int]]:
    """How well each operation expresses each aspect, 0 to 10, added over the readers."""
    return {a: {o: sum(r[a][i] for r in _DATA['seven']) for i, o in enumerate(_DATA['operations'])} for a in ASPECTS}


def choices(name: str) -> List[List[Tuple[str, str]]]:
    """The three laws each reader chose for a pattern, best first, as (column, row)."""
    return [[(law[0], law[1]) for law in reader.split()] for reader in _DATA['cells'][name]]


def seven_score(pairing: Pairing) -> int:
    table = ratings()
    return sum(table[a][pairing[a]] for a in ASPECTS)


def _tables() -> Tuple[Dict, Dict]:
    cells: Dict = {}
    lines: Dict = {}
    for name, (column, row) in PLACE.items():
        for reader in choices(name):
            for weight, (c, r) in zip((3, 2, 1), reader):
                cells[name, c, r] = cells.get((name, c, r), 0) + weight
                for key in (('column', column, c), ('row', row, r)):
                    lines[key] = lines.get(key, 0) + weight
    return cells, lines


_CELLS, _LINES = _tables()


def cell_score(pairing: Pairing) -> int:
    """3, 2 or 1 whenever a reader's first, second or third choice is the pattern's own law."""
    return sum(_CELLS.get((name, pairing[c], pairing[r]), 0) for name, (c, r) in PLACE.items())


def line_score(pairing: Pairing) -> int:
    """The same for getting the column right, plus the same for getting the row right."""
    return sum(_LINES.get((kind, a, pairing[a]), 0) for kind in ('column', 'row') for a in ASPECTS)


def readers_who_found(name: str, pairing: Pairing) -> int:
    column, row = PLACE[name]
    return sum((pairing[column], pairing[row]) in reader for reader in choices(name))


def all_pairings() -> List[Pairing]:
    return [dict(zip(ASPECTS, p)) for p in permutations(OPERATIONS)]


def rank(score: Callable[[Pairing], int], pairing: Pairing, among: List[Pairing]) -> int:
    """1 for the best. Pairings that score the same share the better rank."""
    own = score(pairing)
    return 1 + sum(score(p) > own for p in among)


def scores() -> Dict[str, Dict[str, Tuple[int, int]]]:
    """For each named pairing: what it scores on each test, and its rank among all 5040."""
    everyone = all_pairings()
    tests = {'seven': seven_score, 'cells': cell_score, 'lines': line_score}
    seen = {test: sorted((f(p) for p in everyone), reverse=True) for test, f in tests.items()}
    return {name: {test: (f(p), 1 + sum(x > f(p) for x in seen[test])) for test, f in tests.items()}
            for name, p in PAIRINGS.items()}


if __name__ == '__main__':
    if sys.argv[1:] == ['--page']:
        from .pattern_page import page
        sys.stdout.write(page())
    else:
        for which, tests in scores().items():
            print(f'{which:8}', '  '.join(f'{t} {value} (rank {place} of 5040)' for t, (value, place) in tests.items()))
        for law in ('list', 'table', 'readers'):
            found = {n: readers_who_found(n, PAIRINGS[law]) for n in PLACE}
            print(f'{law:8} found by all {READERS_49}:', ', '.join(n for n, k in found.items() if k == READERS_49))
        print('best of all on lines:', max(all_pairings(), key=line_score))
        print({o: MEANING[o] for o in OPERATIONS}, len(LAWS))
