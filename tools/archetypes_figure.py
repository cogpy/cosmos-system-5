#!/usr/bin/env python3
"""
Draws docs/figures/archetypes.svg from torch_nnn/archetypes.py: the images in the names, and terms made of them.

    python3 tools/archetypes_figure.py
"""

from axis_figure import GROUND, HIGH, LEFT, TOP, WIDE, column, grow, leaves
from ngram_figures import GREY, INK, Drawing

from torch_nnn.archetypes import name, steps
from torch_nnn.faces import CODES
from torch_nnn.matula import nth_prime
from torch_nnn.world_axis import branches, hold, layers

ROCK, LOW, STEP = '#c9ced6', 214, 18
TALL = HIGH - 62


def panel(d: Drawing, i: int, m: int, sub: str) -> None:
    """What stands on the ground, or on a mountain with a step for each centre round everything."""
    k, top = steps(m)
    if top == 1:
        k, top = 0, m                       # a ladder by itself is a ladder, not a bare mountain
    x, y = LEFT + (i % 4 + 0.5) * WIDE, TOP + (i // 4) * TALL + LOW - 62
    for n in range(k):
        half = 104 - 15 * n
        d.shape([(x - half, y - STEP * n), (x + half, y - STEP * n), (x + half, y - STEP * (n + 1)), (x - half, y - STEP * (n + 1))], '#fff', 1.5, ROCK)
    d.line((x - 112, y), (x + 112, y), GROUND, 3)
    grow(d, top, (x, y - STEP * k), min(36.0, 184 / leaves(top)), min(32.0, (132 - STEP * k) / layers(top)), 6.5, False, [False], True)
    words = name(m)
    # a long name goes on two lines, broken at its comma
    first, _, rest = words.partition(', ') if len(words) > 34 else (words, '', '')
    d.text(x, y + 26, first + (',' if rest else ''), 15, INK, 600)
    if rest:
        d.text(x, y + 45, rest, 15, INK, 600)
    d.text(x, y + (65 if rest else 46), sub, 13, GREY)


def star(n: int) -> int:
    return hold(hold(*[1] * n))


def main() -> None:
    images = [(column(1), 'nothing in it'), (column(2), 'one in it'), (column(3), 'each in the next'), (star(2), 'holds two'),
              (star(3), 'holds three'), (star(4), 'holds four'), (star(5), 'holds five'), (star(6), 'holds six'), (star(7), 'holds seven'),
              (nth_prime(star(2)), 'one round it'), (hold(hold(2, 1)), 'one tip holds another'), (hold(hold(2, 2)), 'both tips do')]
    terms = [star(2) ** 3, star(4) * star(3), hold(hold(2, 2)) * column(2) ** 2, column(3) ** 3,
             column(3) * column(2) ** 3, star(3) * 2 ** 5, column(3, column(2) ** 3), column(7, 2 ** 2)]
    rows = (len(images) + len(terms)) // 4
    d = Drawing(TOP + rows * TALL + 34)
    d.text(40, 44, 'The images in the names', 24, INK, 600, 'start')
    d.text(40, 72, 'The grey line is the ground, what is outside everything. Up is inward, and a yellow dot is a centre with nothing in it.', 15, anchor='start')
    for i, (m, sub) in enumerate(images):
        # a figure by itself is a closed term, so its name as one thing among others is asked for with a seed beside it
        k, top = steps(m)
        alone = name(m) if top == 1 else name(hold(*branches(m), 1)).split(', Beside ')[0].split(' and a Seed')[0]
        x, y = LEFT + (i % 4 + 0.5) * WIDE, TOP + (i // 4) * TALL + LOW - 62
        d.line((x - 112, y), (x + 112, y), GROUND, 3)
        grow(d, m, (x, y), min(36.0, 184 / leaves(m)), min(32.0, 132 / layers(m)), 6.5, False, [False], True)
        d.text(x, y + 26, alone, 15, INK, 600)
        d.text(x, y + 46, sub, 13, GREY)
    y = TOP + 3 * TALL - 12
    d.text(40, y + 4, 'Terms of System 9', 19, INK, 600, 'start')
    for i, m in enumerate(terms):
        assert CODES[m].startswith('9T')
        panel(d, len(images) + i, m, CODES[m])
    d.save('archetypes.svg')


if __name__ == '__main__':
    main()
