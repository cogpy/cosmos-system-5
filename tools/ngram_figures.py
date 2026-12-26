#!/usr/bin/env python3
"""
Draws docs/figures/enneagram-49.svg and docs/figures/turning-stars.svg from
torch_nnn/ngram.py.

    python3 tools/ngram_figures.py
"""

import sys
from math import cos, pi, sin, sqrt
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from torch_nnn.ngram import Cycle, cycles, informing, place, side, star  # noqa: E402

XY = Tuple[float, float]
BLUE, ORANGE, INK, GREY, RING = '#257de0', '#f47230', '#191919', '#666666', '#c9c9c9'
SIDES = (BLUE, ORANGE)
WIDTH = 1200


class Drawing:
    def __init__(self, height: int) -> None:
        self.height = height
        self.parts: List[str] = []

    def text(self, x: float, y: float, words: object, size: float = 14, fill: str = GREY,
             weight: int = 400, anchor: str = 'middle') -> None:
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
                          f'font-weight="{weight}" text-anchor="{anchor}">{words}</text>')

    def shape(self, points: List[XY], stroke: str, width: float = 1.2, fill: str = 'none',
              opacity: float = 1, dash: str = '') -> None:
        path = ' '.join(f'{x:.1f},{y:.1f}' for x, y in points)
        dashes = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(f'<polygon points="{path}" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" '
                          f'stroke-width="{width}" stroke-linejoin="round"{dashes}/>')

    def line(self, a: XY, b: XY, stroke: str, width: float) -> None:
        self.parts.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
                          f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"/>')

    def dot(self, at: XY, radius: float, fill: str, stroke: str = '#fff', width: float = 2) -> None:
        self.parts.append(f'<circle cx="{at[0]:.1f}" cy="{at[1]:.1f}" r="{radius}" fill="{fill}" '
                          f'stroke="{stroke}" stroke-width="{width}"/>')

    def save(self, name: str) -> None:
        path = ROOT / 'docs' / 'figures' / name
        path.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{self.height}" '
            f'viewBox="0 0 {WIDTH} {self.height}" font-family="Inter,Helvetica,Arial,sans-serif">\n'
            f'<rect width="{WIDTH}" height="{self.height}" fill="#fff"/>\n' + '\n'.join(self.parts) + '\n</svg>\n')
        print(path.relative_to(ROOT))


def around(centre: XY, radius: float, part: float) -> XY:
    """The point this part of the way round a circle, clockwise from the top."""
    return centre[0] + radius * sin(2 * pi * part), centre[1] - radius * cos(2 * pi * part)


def flat(centre: XY, spot: Tuple[int, int, int], scale: float) -> XY:
    """A spot of the triangular grid on the page, with point 1 at the top."""
    x, y, z = spot
    return centre[0] + (z - x) / 2 * scale, centre[1] - y * sqrt(3) / 2 * scale


def circle_figure(d: Drawing, centre: XY, radius: float, n: int, shown: List[Cycle], dot: float,
                  labels: float = 0, still: bool = True, triples: bool = True) -> None:
    at = lambda p: around(centre, radius, p / n ** 2)  # noqa: E731
    d.dot(centre, radius, 'none', RING, 1)
    for c in shown:
        d.shape([at(p) for p in c], '#8a8a8a', 1.2 if triples else .8)
        for offset, colour in enumerate(SIDES) if triples else ():
            d.shape([at(p) for p in c[offset::2]], colour, 2, colour, .12)
    for c in shown:
        for p in c:
            d.dot(at(p), dot, SIDES[side(n, p)])
            if labels:
                # Pull the labels of neighbouring points apart
                shift = sum(p - q for q in c if abs(p - q) == 1) * .018 if n > 3 else 0
                x, y = around(centre, radius + labels, p / n ** 2 + shift)
                d.text(x, y + 5, p, 14 if n == 3 else 12, INK)
    if still:
        d.shape([at(p) for p in informing(n)], GREY, 1.2, dash='2 4')
        for p in informing(n):
            d.dot(at(p), 5, '#fff', GREY)
            x, y = around(centre, radius + 20, p / n ** 2)
            d.text(x, y + 5, p, 13)


def enneagram_49() -> None:
    d = Drawing(850)
    d.text(40, 44, 'From 9 points to 49: the enneagram and its two triples', 24, INK, 600, 'start')
    d.text(40, 72, 'Points move in cycles of six. Every other point of a cycle makes a triple, so each cycle holds two.',
           15, anchor='start')
    for x, fill, words in ((46, BLUE, 'first triple (Form in System 4)'), (296, ORANGE, 'second triple (Emptiness)'),
                           (516, '#fff', 'still point')):
        d.dot((x, 98), 5.5, fill, GREY if fill == '#fff' else fill)
        d.text(x + 14, 103, words, anchor='start')

    centre = (210, 340)
    d.text(centre[0], 150, 'Two tetrahedra, seen corner-on', 16, INK, 600)
    for turned, stroke, fill, width in ((1, GREY, '#efefef', 1.4), (0, INK, 'none', 2.4)):
        corners = [around(centre, 150, k / 6) for k in (turned, turned + 2, turned + 4)]
        d.shape(corners, stroke, width, fill)
        for corner in corners:
            d.line(corner, centre, stroke, width)
    for k, p in enumerate(cycles(3)[0]):
        x, y = around(centre, 75, k / 6)
        d.dot((x, y), 14, SIDES[side(3, p)])
        d.text(x, y + 5, p, 14, '#fff', 600)

    d.text(600, 150, 'n = 3: 9 = 3 + 6', 16, INK, 600)
    circle_figure(d, (600, 340), 145, 3, cycles(3), 7, 20)
    d.text(990, 150, 'n = 7: 49 = 7 + 42', 16, INK, 600)
    circle_figure(d, (990, 340), 145, 7, cycles(7), 5.5, triples=False)
    for x, first, second in ((210, 'Six edge midpoints = the six moving terms', 'Opposite dots are the pairs 1-8, 2-7, 4-5'),
                             (600, 'The same six terms on the circle', 'Grey path: 1 4 2 8 5 7'),
                             (990, 'All seven cycles together', 'Still points are the multiples of 7')):
        d.text(x, 522, first)
        d.text(x, 541, second)

    d.text(40, 600, 'The seven cycles of the 49-point figure, one at a time', 16, INK, 600, 'start')
    for i, c in enumerate(cycles(7)):
        x = 110 + i * 163.5
        circle_figure(d, (x, 705), 58, 7, [c], 4.5, 14, still=False)
        d.text(x, 805, ' '.join(map(str, c)), 13)
    d.text(40, 836, 'After S. L. Andersen, Foundations of Number, Structure, and Pattern (1998). '
                    'The 49-point figure is computed from his rule; he did not draw it.', 12, anchor='start')
    d.save('enneagram-49.svg')


def two_triangles(d: Drawing, centre: XY, n: int, scale: float, dot: float, size: float, frame: float) -> None:
    for turned, stroke, fill in ((0, INK, 'none'), (1, GREY, '#f3f3f3')):
        d.shape([around(centre, frame, (turned + k) / 6) for k in (0, 2, 4)], stroke, 1.6, fill)
    if n == 7:
        d.shape([flat(centre, place(n, p), scale) for p in cycles(n)[4]], GREY, 1.4, dash='3 4')
    for p in range(1, n * n):
        if p % n:
            x, y = flat(centre, place(n, p), scale)
            d.dot((x, y), dot, SIDES[side(n, p)], width=1.5)
            d.text(x, y + size * .36, p, size, '#fff', 600)
    d.dot(centre, 5, '#fff', INK, 1.5)


def turning_stars() -> None:
    d = Drawing(735)
    d.text(40, 44, '1, 7, 43, 253: one centre and a figure that turns in sixes', 24, INK, 600, 'start')
    d.text(40, 72, 'One step of the enneagram is a 60° turn. Everything moves except the centre.', 15, anchor='start')
    two_triangles(d, (190, 350), 3, 92 / 3, 15, 14, 155)
    two_triangles(d, (560, 350), 7, 47 / 3, 12.5, 12, 205)
    for spot in sorted(star(7)):
        middle = spot == (0, 0, 0)
        fill = '#fff' if middle else BLUE if max(map(abs, spot)) <= 6 else ORANGE
        d.dot(flat((980, 350), spot, 18.6), 6.6, fill, INK if middle else '#fff', 1.5)
    for x, title, lines in (
        (190, '7 = 1 + 6', ('System 4: terms 1 4 2 8 5 7', 'Blue is Form, orange is Emptiness')),
        (560, '43 = 1 + 6·7', ('The moving points of the 49-point figure', 'Blue 21 and orange 21, two triangles',
                               'Dashed: one cycle, ' + ' '.join(map(str, cycles(7)[4])))),
        (980, '253 = 1 + 6·42', ('The seventh star number', 'Blue hexagon 127, orange tips 126',
                                 'Its 252 dots turn as 42 groups of six')),
    ):
        d.text(x, 130, title, 17, INK, 600)
        for i, words in enumerate(lines):
            d.text(x, 620 + i * 21, words)
    d.text(40, 712, 'Exact: the counts and the 60° turns. Not shown: any link between single dots and named patterns.',
           13, anchor='start')
    d.save('turning-stars.svg')


if __name__ == '__main__':
    enneagram_49()
    turning_stars()
