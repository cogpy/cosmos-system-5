#!/usr/bin/env python3
"""
Draws docs/figures/city-and-world.svg from torch_nnn/city.py: every term of System 8 and every term of
System 9, each as nested circles, with the same place in all three large blocks for the same term.

    python3 tools/city_figure.py
"""

from html import escape
from typing import Callable, List, Sequence, Tuple

from ngram_figures import GREY, INK, ROOT, Drawing
from term_diagrams import Disc, disc, settle

from torch_nnn.archetypes import name
from torch_nnn.city import CITY, halves, new, twins
from torch_nnn.polygraph import called, partition, sort_of

SIDE, BODY = 34.0, 11.5                    # a square, and the radius of a term of System 8 in it
ACROSS, DOWN = 13, 11                      # 143 squares
GAP, EDGE, TOP = 74.0, 44.0, 216.0
COLOUR = {'closed': '#257de0', 'open': '#f47230', '2-bridge': '#00b894', '3-bridge': '#6a4ce2', '4-bridge': '#f2a600'}
BLOCK = ACROSS * SIDE
WIDE = 2 * EDGE + 3 * BLOCK + 2 * GAP

Paint = Tuple[str, List[Tuple[str, float]], float]      # what is said on hovering, the colours of the ground from left to right, and how strong the circles are
Key = Tuple[str, float, str]


def circles(m: int, radius: float) -> str:
    """A term as circles in one another, the size of a square."""
    term = called(m).term
    if len(term) == 1:
        size, inside = disc(term[0]).r, (disc(term[0]),)
    else:
        size, inside, _ = settle(term, False)
    k, out = radius / size, []

    def draw(c: Disc, x: float, y: float) -> None:
        out.append(f'<circle cx="{x * k:.1f}" cy="{y * k:.1f}" r="{c.r * k:.1f}"/>')
        for i in c.inside:
            draw(i, x + i.x, y + i.y)
    for c in inside:
        draw(c, c.x, c.y)
    return ''.join(out)


def slim(x: float) -> str:
    return f'{x:g}'.removeprefix('0') or '0'


class Picture(Drawing):
    def __init__(self, high: float) -> None:
        super().__init__(round(high))

    def square(self, x: float, y: float, paint: Paint, body: str) -> None:
        said, ground, faint = paint
        rects = ''.join(f'<rect x="{-16 + 32 * i / len(ground):.0f}" y="-16" width="{32 / len(ground):.0f}" height="32" fill="{fill}" fill-opacity="{slim(deep)}" stroke="none"/>'
                        for i, (fill, deep) in enumerate(ground))
        self.parts.append(f'<g transform="translate({x + SIDE / 2:.0f} {y + SIDE / 2:.0f})"><title>{escape(said)}</title>{rects}'
                          + (f'<g opacity="{slim(faint)}">{body}</g></g>' if faint < 1 else f'{body}</g>'))

    def key(self, x: float, y: float, fill: str, deep: float, words: str) -> None:
        self.parts.append(f'<rect x="{x}" y="{y - 16}" width="20" height="20" fill="{fill}" fill-opacity="{slim(deep)}"/>')
        self.text(x + 30, y, words, 19, INK, anchor='start')

    def whole(self) -> str:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDE:.0f}" height="{self.height}" viewBox="0 0 {WIDE:.0f} {self.height}" '
                f'font-family="Inter,Helvetica,Arial,sans-serif">\n<rect width="100%" height="100%" fill="#fff"/>\n' + '\n'.join(self.parts) + '\n</svg>\n')


def at(i: int, across: int = ACROSS) -> Sequence[float]:
    return i % across * SIDE, i // across * SIDE


def picture(title: str, sub: str, heads: Sequence[Tuple[str, str]], paint: Callable[[int], Paint],
            left_key: Sequence[Key], right_key: Sequence[Key]) -> str:
    """The city with its two forms in the world on either side, and the bridges below. paint is asked for each square by its term."""
    half = DOWN * SIDE
    below = TOP + 2 * half + 30
    d = Picture(below + 7 * SIDE + 148)
    d.text(WIDE / 2, 50, title, 34, INK, 600)
    d.text(WIDE / 2, 84, sub, 20)
    city: List[List[int]] = [*halves(CITY)]
    d.parts.append('<defs>' + ''.join(f'<g id="t{m}">{circles(m, BODY)}</g>' for part in city for m in part) + '</defs>')
    d.parts.append(f'<g fill="#fff" fill-opacity=".8" stroke="{INK}" stroke-width=".8">')
    left = [EDGE + i * (BLOCK + GAP) for i in range(3)]
    for h, part in enumerate(city):
        for i, m in enumerate(part):
            x, y = at(i)
            y += TOP + h * (half + 30)
            body = f'<use href="#t{m}"/>'
            closed, opened = twins(m)
            d.square(left[0] + x, y, paint(closed), f'<circle r="14.6" fill="none" stroke-width="2"/>{body}')
            d.square(left[1] + x, y, paint(m), body)
            d.square(left[2] + x, y, paint(opened), f'{body}<circle cx="12.6" cy="12.6" r="2.9" fill="{INK}" fill-opacity="1"/>')
    bridges = sorted(new(), key=lambda m: (partition(m)[-1], partition(m), m))
    wide = 7 * SIDE
    start = (WIDE - 3 * wide - 2 * 30) / 2
    foot = below + 104
    for i, m in enumerate(bridges):
        x, y = at(i % 49, 7)
        d.square(start + i // 49 * (wide + 30) + x, foot + y, paint(m), circles(m, 14.5))
    d.parts.append('</g>')
    for x, (big, small) in zip(left, heads):
        d.text(x + BLOCK / 2, TOP - 50, big, 25, INK, 600)
        d.text(x + BLOCK / 2, TOP - 22, small, 20)
    d.text(left[1] + BLOCK / 2, TOP + half + 22, '143 above, 143 below', 20)
    for a, b in ((left[1] - 14, left[0] + BLOCK + 14), (left[1] + BLOCK + 14, left[2] - 14)):
        y = TOP + half + 15
        d.line((a, y), (b, y), GREY, 3)
        s = 1 if b > a else -1
        d.line((b, y), (b - s * 11, y - 8), GREY, 3)
        d.line((b, y), (b - s * 11, y + 8), GREY, 3)
    d.text(WIDE / 2, foot - 46, heads[3][0], 25, INK, 600)
    d.text(WIDE / 2, foot - 18, heads[3][1], 20)
    # the key stands on both sides of the bridges
    for x, keys in ((EDGE, left_key), (start + 3 * wide + 110, right_key)):
        for i, k in enumerate(keys):
            d.key(x, foot + 60 + i * 36, *k)
    return d.whole()


def figure() -> str:
    def paint(m: int) -> Paint:
        e = called(m)
        return f"{e.code} {name(m) if e.code.startswith('9') else e.name}", [(COLOUR[sort_of(partition(m))], .26)], 1
    return picture('The city inside the world', 'Each square is one term. The same place in the three large blocks is the same term of System 8.',
                   [('286 in the world', 'one more centre round each'), ('The city: 286', 'the terms of System 8'), ('286 in the world', 'one more centre beside each'),
                    ('147 new in the world', 'the bridges, in three squares of 7 x 7')], paint,
                   [(COLOUR['closed'], .45, 'closed: one centre round all'), (COLOUR['open'], .45, 'open: an empty centre alone')],
                   [(COLOUR[f'{k}-bridge'], .45, f'bridge, smallest part {k}') for k in (2, 3, 4)])


def main() -> None:
    path = ROOT / 'docs' / 'figures' / 'city-and-world.svg'
    path.write_text(figure(), encoding='utf-8')
    print(path.relative_to(ROOT))


if __name__ == '__main__':
    main()
