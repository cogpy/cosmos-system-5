#!/usr/bin/env python3
"""
Draws docs/figures/seven-operations.svg and pattern-cycles.svg from
torch_nnn/operations.py, pattern_fit.py and ngram.py.

    python3 tools/operations_figure.py
"""

from ngram_figures import GREY, INK, Drawing

from torch_nnn.ngram import cycles, matrix, move
from torch_nnn.operations import LAWS, MEANING, OPERATIONS
from torch_nnn.pattern_fit import ASPECTS, CHART_ORDER, PAIRINGS, PATTERNS, READERS_49, particular, readers_who_found

SHADES = ('#ffffff', '#dcebf5', '#b3d3e8', '#7fb5d6', '#3f8fbf')     # found by 0 to 4 readers
LEFT, TOP, WIDE, HIGH = 128, 178, 150, 80
CYCLES = ('#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2')


def box(d: Drawing, x: float, y: float, fill: str) -> None:
    d.parts.append(f'<rect x="{x}" y="{y}" width="{WIDE}" height="{HIGH}" fill="{fill}" stroke="#b9b9b9" stroke-width="1"/>')


def lines(formula: str) -> list:
    """A long law goes on two lines, broken where it says something in words or at the equals sign."""
    if len(formula) <= 26:
        return [formula]
    cut = formula.index(', ') + 1 if ', ' in formula else formula.index(' = ')
    return [formula[:cut].strip(), formula[cut:].strip()]


def operations() -> None:
    pairing = PAIRINGS['list']
    aspect = {o: a for a, o in pairing.items()}
    d = Drawing(TOP + 7 * HIGH + 78)
    d.text(40, 44, 'Seven operations, 49 laws, and the patterns that land on them', 24, INK, 600, 'start')
    d.text(40, 72, 'Each cell is the column’s operation applied to what the row’s operation makes.', 15, anchor='start')
    d.text(40, 104, 'Readers who found the law for the pattern', anchor='start')
    for k, shade in enumerate(SHADES):
        d.parts.append(f'<rect x="{344 + k * 58}" y="92" width="22" height="16" fill="{shade}" stroke="#8a8a8a"/>')
        d.text(372 + k * 58, 105, k, 13, anchor='start')
    d.text(640, 105, f'of {READERS_49}', 13, anchor='start')
    for i, o in enumerate(OPERATIONS):
        x = LEFT + i * WIDE + WIDE / 2
        d.text(x, TOP - 34, f'{o}   {MEANING[o]}', 15, INK, 600)
        d.text(x, TOP - 14, aspect[o], 13)
        y = TOP + i * HIGH + HIGH / 2
        d.text(LEFT - 12, y - 2, f'{o}   {MEANING[o]}', 14, INK, 600, 'end')
        d.text(LEFT - 12, y + 17, aspect[o], 13, anchor='end')
    for i, c in enumerate(OPERATIONS):
        for j, r in enumerate(OPERATIONS):
            x, y = LEFT + i * WIDE, TOP + j * HIGH
            name = PATTERNS[aspect[r]][aspect[c]]
            box(d, x, y, SHADES[readers_who_found(name, pairing)])
            law = lines(LAWS[c][r].formula)
            d.text(x + WIDE / 2, y + (32 if len(law) == 1 else 26), name, 14 if len(name) < 19 else 12, INK, 600)
            for k, part in enumerate(law):
                d.text(x + WIDE / 2, y + (57 if len(law) == 1 else 48 + 17 * k), part, 13 if len(part) < 24 else 11.5 if len(part) < 28 else 10, INK)
    foot = TOP + 7 * HIGH + 30
    d.text(40, foot, 'Laws: standard for combinatorial species. Pattern names: Pattern Dynamics, Tim Winton. '
                     'The pairing of aspects with operations is this project’s, and is partly unsettled.', 13, anchor='start')
    d.text(40, foot + 22, 'A = X·F(A) is what the rule F grows. B is grown by what the row makes.', 13, GREY, anchor='start')
    assert set(ASPECTS) == set(pairing)
    d.save('seven-operations.svg')


def badge(d: Drawing, x: float, y: float, k: int) -> None:
    d.dot((x, y), 10, CYCLES[k], '#fff', 1)
    d.text(x, y + 4.5, 'ABCDEFG'[k], 12, '#fff' if k not in (2, 3, 4) else INK, 700)


def pattern_cycles() -> None:
    d = Drawing(866)
    d.text(40, 44, 'The chart is a matrix of moves', 24, INK, 600, 'start')
    d.text(40, 72, 'Row: the side a point stands on. Column: the side it goes to. Grey: a side with itself, universal. '
                   'The rest are particular, in cycles of six.', 15, anchor='start')

    left, top, cell = 78, 176, 62
    d.text(40, 118, 'n = 3: Campbell’s System 4', 16, INK, 600, 'start')
    d.text(left + 1.5 * cell, 146, 'to side', 13)
    d.text(40, top - 10, 'from', 13, anchor='start')
    for a, row in enumerate(matrix(3)):
        d.text(left + (a + .5) * cell, top - 10, a + 1, 13)
        d.text(left - 14, top + (a + .5) * cell + 5, a + 1, 13)
        for b, p in enumerate(row):
            x, y = left + b * cell, top + a * cell
            d.parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{"#e2e2e2" if a == b else "#fff"}" stroke="#b9b9b9"/>')
            d.text(x + cell / 2, y + cell / 2 + 7, p, 20, INK, 600)
    for k, words in enumerate(('Universal: 3 6 9', 'Particular: 1 4 2 8 5 7', 'Sides visited: 1 2 1 3 2 3')):
        d.text(40, 392 + k * 22, words, 14, INK, anchor='start')

    d.text(40, 492, 'The one rule', 16, INK, 600, 'start')
    for k, words in enumerate(('next side = this side − the last', 'on a clock of n + 1 hours', '',
                               'n = 3: 1, 2, then 2 − 1 = 1,', 'then 1 − 2 = −1, which is 3, …', '',
                               'Any two different sides come', 'round again in six steps.', '',
                               'Opposite steps differ only in', 'sign: a, b, b − a, −a, −b, a − b')):
        d.text(40, 520 + k * 22, words, 14, anchor='start')

    left, top, wide, high = 392, 176, 111, 88
    where = {p: k for k, c in enumerate(cycles(7)) for p in c}
    d.text(left - 92, 118, 'n = 7: Pattern Dynamics, in the order of its own chart', 16, INK, 600, 'start')
    for i, a in enumerate(CHART_ORDER):
        d.text(left + (i + .5) * wide, top - 28, i + 1, 13)
        d.text(left + (i + .5) * wide, top - 10, a, 13, INK, 600)
        d.text(left - 10, top + (i + .5) * high - 2, a, 13, INK, 600, 'end')
        d.text(left - 10, top + (i + .5) * high + 15, i + 1, 13, anchor='end')
    for p in range(1, 50):
        a, b = move(7, p)
        x, y = left + (b - 1) * wide, top + (a - 1) * high
        d.parts.append(f'<rect x="{x}" y="{y}" width="{wide}" height="{high}" fill="{"#e2e2e2" if a == b else "#fff"}" stroke="#b9b9b9"/>')
        parts = PATTERNS[CHART_ORDER[a - 1]][CHART_ORDER[b - 1]].split('/')
        words = [parts[0] + '/', parts[1]] if len(parts) == 2 else parts
        for k, word in enumerate(words):
            d.text(x + wide / 2, y + (62 if len(words) == 1 else 55) + 16 * k, word, 13, INK, 600)
        if a != b:
            badge(d, x + 18, y + 19, where[p])
        d.text(x + wide - 12, y + 23, p, 12, anchor='end')
    for k, (signs, _) in enumerate(particular()):
        x = 300 + k * 128
        badge(d, x + 6, 823, k)
        d.text(x + 24, 828, ', '.join(str(s).replace('-', '−') for s in signs), 13, INK, anchor='start')
    d.text(40, 828, 'Profile: first three sides, signed', 13, anchor='start')
    d.text(40, 852, 'Pattern names: Pattern Dynamics, Tim Winton. Points: S. L. Andersen’s second-power N-Gram for 7. '
                    'Numbering the aspects by the chart is a choice, and the cycles depend on it. The diagonal does not.', 12, anchor='start')
    d.save('pattern-cycles.svg')


if __name__ == '__main__':
    operations()
    pattern_cycles()
