#!/usr/bin/env python3
"""
Draws docs/figures/world-axis.svg from torch_nnn/world_axis.py: System 9 terms as columns on the ground.

    python3 tools/axis_figure.py
"""

from typing import List, Tuple

from ngram_figures import GREY, INK, Drawing

from torch_nnn.faces import CODES
from torch_nnn.world_axis import BY_NUMBER, branches, hold, layers, upside_down

WOOD, LIGHT, MARK, GROUND = '#7a5c3e', '#f2b632', '#257de0', '#8a8a8a'
WIDE, HIGH, LEFT, TOP = 280, 312, 40, 96


def column(n: int, top: int = 1) -> int:
    """n centres, each inside the one below, the last holding top."""
    for _ in range(n):
        top = hold(top)
    return top


def leaves(m: int) -> int:
    return sum(map(leaves, branches(m))) or 1


def middle(held: Tuple[int, ...]) -> List[int]:
    """The tallest in the middle and the rest on either side of it."""
    out: List[int] = []
    for i, b in enumerate(sorted(held, key=lambda b: (-layers(b), -b))):
        out.insert(0 if i % 2 else len(out), b)
    return out


def grow(d: Drawing, m: int, foot: Tuple[float, float], wide: float, step: float, weight: float, turned: bool, spot: List[bool],
         ground: bool = False) -> None:
    """The branches inside m, rising from foot. With turned, the first summit reached is marked."""
    held = middle(branches(m))
    at = foot[0] - wide * leaves(m) / 2
    for b in held:
        share = leaves(b) * wide
        here = (at + share / 2, foot[1] - step)
        at += share
        d.line((here[0], foot[1]) if ground else foot, here, WOOD, weight)      # columns stand apart on the ground
        grow(d, b, here, wide, step, max(weight * 0.88, 2.4), turned, spot)
        if branches(b):
            d.dot(here, 4.6, WOOD, WOOD, 1)
        else:
            marked = turned and not spot[0]
            spot[0] = spot[0] or marked
            d.dot(here, 8.5, MARK if marked else LIGHT, '#fff', 2)


def panel(d: Drawing, i: int, m: int, title: str, sub: str = '', turned: bool = False, planted: bool = False) -> None:
    x, y = LEFT + (i % 4 + 0.5) * WIDE, TOP + (i // 4) * HIGH + 214
    d.line((x - 104, y), (x + 104, y), GROUND, 3)
    grow(d, m, (x, y), min(38.0, 190 / leaves(m)), min(34.0, 188 / layers(m)), 7, turned, [False], True)
    if planted:
        d.dot((x, y), 8.5, MARK)
    d.text(x, y + 28, title, 14.5, INK, 600)
    d.text(x, y + 49, sub or CODES[m], 13.5, GREY)


def main() -> None:
    d = Drawing(TOP + 3 * HIGH + 4)
    d.text(40, 44, 'Terms of System 9 as forms of the world axis', 24, INK, 600, 'start')
    d.text(40, 72, 'The grey line is the ground, what is outside everything. A yellow dot is a summit, an innermost centre. '
                   'Numbers are van der Sluijs’s motifs.', 15, anchor='start')
    crown = column(6, 2 ** 3)
    shapes = {
        65: column(9), 264: column(5) * column(4), 266: column(3) ** 3, 246: 2 ** 9, 249: column(7, 2 ** 2), 257: crown,
        261: hold(column(4) ** 2), 260: column(3, hold(4) ** 2), 224: hold(column(2) ** 4)}
    short = {246: 'nine sectors', 224: 'four branches surrounding', 260: 'the extensions fork again', 261: 'the bottom forks',
             249: 'the summit forks', 257: 'three at the summit'}
    for i, (number, m) in enumerate(shapes.items()):
        assert BY_NUMBER[number].shows(m) and CODES[m].startswith('9T')
        panel(d, i, m, f'{number} {short.get(number, BY_NUMBER[number].title)}')
    (over,) = [x for x in upside_down(crown)]
    panel(d, 9, crown, '262 the inverted tree: before', turned=True)
    panel(d, 10, over, '… and after', f'{CODES[over]}, the blue summit in the ground', planted=True)
    d.save('world-axis.svg')


if __name__ == '__main__':
    main()
