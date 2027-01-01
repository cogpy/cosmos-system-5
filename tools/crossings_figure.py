#!/usr/bin/env python3
"""
Draws docs/figures/crossings.svg from torch_nnn/crossings.py: a wall as a door, the doors of System 4,
and the terms that grow from one term.

    python3 tools/crossings_figure.py
"""

from typing import Dict, Tuple

from apl_figure import KIND
from ngram_figures import INK, Drawing

from torch_nnn.algebra import kind
from torch_nnn.atlas import discs
from torch_nnn.crossings import depth, doors, pairs, walls
from torch_nnn.flips import terms
from torch_nnn.matula import nth_prime
from torch_nnn.polygraph import called

GO, SOFT = '#257de0', '#7a7a7a'


def ring(d: Drawing, x: float, y: float, r: float, colour: str = SOFT, width: float = 2, fill: float = .1) -> None:
    d.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{colour}" fill-opacity="{fill}" stroke="{colour}" stroke-width="{width}"/>')


def term(d: Drawing, m: int, x: float, y: float, r: float) -> None:
    flat = discs(called(m).term)
    most = max((flat[i] ** 2 + flat[i + 1] ** 2) ** .5 + flat[i + 2] for i in range(0, len(flat), 3))
    for i in range(0, len(flat), 3):
        ring(d, x + flat[i] * r / most, y + flat[i + 1] * r / most, flat[i + 2] * r / most, KIND[kind(m)], 2, .13)


def door(d: Drawing, a: Tuple[float, float], b: Tuple[float, float], r: float, sort: str) -> None:
    """A line from one term to the next, kept clear of both."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    long = (dx * dx + dy * dy) ** .5
    ends = [(a[0] + dx * r / long, a[1] + dy * r / long), (b[0] - dx * r / long, b[1] - dy * r / long)]
    dash = ' stroke-dasharray="3 7"' if sort == 'triad' else ''
    d.parts.append(f'<line x1="{ends[0][0]:.1f}" y1="{ends[0][1]:.1f}" x2="{ends[1][0]:.1f}" y2="{ends[1][1]:.1f}" stroke="{GO if sort == "coalesced" else INK}" '
                   f'stroke-width="{5 if sort == "coalesced" else 2.2}" stroke-linecap="round"{dash}/>')


def sort_of_door(a: int, b: int) -> str:
    """What the circle that goes in was part of."""
    return next((p.called for p in pairs(called(a).term) if b in p.leads), 'triad')


def one_wall(d: Drawing, y: float) -> None:
    d.text(40, y, 'A wall is a door', 20, INK, 600, 'start')
    for i, (at, words) in enumerate(((98, 'out'), (58, 'on the wall'), (20, 'in'))):
        x = 130 + i * 210
        ring(d, x, y + 82, 58)
        ring(d, x + at, y + 82, 22, GO, 3, .2)
        d.text(x + 20, y + 170, words, 15, INK, 600 if i == 1 else 400)
    d.text(700, y, 'Two that face each other', 20, INK, 600, 'start')
    for i, (held, words, ways) in enumerate((((0, 0), 'coalesced', 'either can go in'), ((1, 0), 'facing', 'only the empty one can'), ((1, 1), 'partly coalesced', 'neither can'))):
        x = 760 + i * 170
        for side, full in zip((-1, 1), held):
            ring(d, x + side * 27, y + 82, 42, GO if not full else SOFT, 3 if not full else 2, .12)
            if full:
                ring(d, x + side * 42, y + 82, 14)
        d.text(x, y + 150, words, 15, INK, 600)
        d.text(x, y + 170, ways, 14)


def system_4(d: Drawing, y: float) -> None:
    d.text(40, y, 'The nine terms of System 4 and their nine doors', 20, INK, 600, 'start')
    d.text(40, y + 26, 'Each step to the right puts one more centre inside another.', 15, anchor='start')
    at: Dict[int, Tuple[float, float]] = {}
    for m in terms(4):
        level = sorted((x for x in terms(4) if depth(x) == depth(m)), key=lambda x: called(x).code)
        at[m] = (96 + depth(m) * 168, y + 170 + (0 if len(level) == 1 else (-82, 82)[level.index(m)] * (1 if depth(m) == 3 else -1)))
    for m in terms(4):
        for x, goes_in in doors(m):
            if goes_in:
                door(d, at[m], at[x], 53, sort_of_door(m, x))
    for m, (x, here) in at.items():
        term(d, m, x, here, 44)
        d.text(x, here + 66, called(m).code, 16, INK, 600)
        d.text(x, here + 84, called(m).name, 13)
    for i in range(7):
        d.text(96 + i * 168, y + 368, i, 15, INK, 600)
    d.text(40, y + 394, 'pairs of centres nested', 14, anchor='start')
    for i, (sort, words) in enumerate((('coalesced', 'one of a coalesced pair goes in'), ('facing', 'the empty one of a facing pair'), ('triad', 'one of a triad'))):
        x = 330 + i * 290
        door(d, (x, y + 389), (x + 46, y + 389), 0, sort)
        d.text(x + 58, y + 394, words, 14, anchor='start')


def growing(d: Drawing, y: float) -> None:
    m = 2 * nth_prime(2)            # one inside another, and one beside them: Campbell's Means
    d.text(40, y, 'What grows from a term has the shape of the term', 20, INK, 600, 'start')
    d.text(40, y + 26, 'Means has four spaces and three walls. Put one more circle in a space and a term of System 4 is there. Put it on a wall and it is a door between two of them.', 15, anchor='start')
    x, middle = 200, y + 128
    ring(d, x - 46, middle, 62)
    ring(d, x - 60, middle, 32)
    ring(d, x + 64, middle, 32)
    for (dx, dy), n in {(96 - 46, -66): 1, (-12, -38): 2, (-60, 0): 3, (64, 0): 4}.items():
        d.text(x + dx, middle + dy + 5, n, 15, INK, 600)
    d.text(x, middle + 92, 'S3-2, Means', 15, INK, 600)
    found = list(walls(m))
    order = {a: [b for x, y in found for a2, b in ((x, y), (y, x)) if a2 == a] for pair in found for a in pair}
    line = [next(a for a, near in order.items() if len(near) == 1 and called(a).code == 'T3')]
    while len(line) < 4:
        line.append(next(b for b in order[line[-1]] if b not in line))
    spaces = {'T2': 1, 'T4': 2, 'T5': 3, 'T3': 4}
    for i, t in enumerate(line):
        here = (500 + i * 190, middle)
        if i:
            door(d, (here[0] - 190, middle), here, 54, 'facing')
        term(d, t, *here, 44)
        d.text(here[0], middle + 68, called(t).code, 16, INK, 600)
        d.text(here[0], middle + 88, f'in space {spaces[called(t).code]}', 14)


def main() -> None:
    d = Drawing(966)
    one_wall(d, 46)
    system_4(d, 276)
    growing(d, 724)
    d.save('crossings.svg')


if __name__ == '__main__':
    main()
