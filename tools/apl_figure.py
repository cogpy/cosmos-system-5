#!/usr/bin/env python3
"""
Draws docs/figures/apl-sequences.svg from torch_nnn/apl.py: the 36 sequences as nested circles.

    python3 tools/apl_figure.py
"""

from html import escape
from math import acos, atan2, cos, hypot, sin
from typing import List, NamedTuple, Tuple

from ngram_figures import INK, Drawing

from torch_nnn.algebra import kind
from torch_nnn.apl import GROUPS, term, title
from torch_nnn.interfaces import Centre, matula

KIND = {'closed': '#257de0', 'open': '#e8602c', 'bridge': '#8a2f7a'}      # told apart in all common colour blindness
MEANS = {'closed': 'one pattern holds all the others', 'open': 'at least one pattern stands alone',
         'bridge': 'several groups, none alone'}
SMALLEST, GAP, RIM, HEAD = 11.5, 2.5, 3.0, 11.0       # the head is the room for a holder's number
ACROSS, WIDE, HIGH, TOP, LEFT = 6, 196, 236, 150, 12


class Placed(NamedTuple):
    x: float
    y: float
    r: float
    centre: Centre
    inside: Tuple['Placed', ...]


def beside(a: Placed, b: Placed, r: float) -> List[Tuple[float, float]]:
    """The two places where a circle of radius r touches both a and b, leaving the gap."""
    ra, rb, d = a.r + r + GAP, b.r + r + GAP, hypot(b.x - a.x, b.y - a.y)
    if d > ra + rb:
        return []
    turn, half = atan2(b.y - a.y, b.x - a.x), acos(max(-1, min(1, (ra * ra + d * d - rb * rb) / (2 * ra * d))))
    return [(a.x + ra * cos(turn + s * half), a.y + ra * sin(turn + s * half)) for s in (1, -1)]


def pack(circles: List[Placed]) -> List[Placed]:
    """Largest first, each as near the middle as it will go."""
    done: List[Placed] = []
    for c in sorted(circles, key=lambda c: -c.r):
        if not done:
            spots = [(0.0, 0.0)]
        elif len(done) == 1:
            spots = [(done[0].x + done[0].r + c.r + GAP, done[0].y)]
        else:
            spots = [s for i, a in enumerate(done) for b in done[:i] for s in beside(a, b, c.r)]
        clear = [s for s in spots if all(hypot(s[0] - o.x, s[1] - o.y) >= o.r + c.r + GAP - 1e-6 for o in done)]
        weight = sum(o.r for o in done) or 1
        middle = sum(o.x * o.r for o in done) / weight, sum(o.y * o.r for o in done) / weight
        x, y = min(clear, key=lambda s: hypot(s[0] - middle[0], s[1] - middle[1]))
        done.append(c._replace(x=x, y=y))
    return done


def bound(circles: List[Placed]) -> Tuple[float, float, float]:
    """A circle round them all, close to the smallest."""
    x, y = sum(c.x for c in circles) / len(circles), sum(c.y for c in circles) / len(circles)
    step = 1.0
    for _ in range(4000):
        far = max(circles, key=lambda c: hypot(c.x - x, c.y - y) + c.r)
        x, y, step = x + (far.x - x) * step * 0.1, y + (far.y - y) * step * 0.1, step * 0.997
    return x, y, max(hypot(c.x - x, c.y - y) + c.r for c in circles)


def place(centre: Centre) -> Placed:
    if not centre.inside:
        return Placed(0, 0, SMALLEST, centre, ())
    packed = pack([place(c) for c in centre.inside])
    x, y, r = bound(packed)
    outer = r + RIM + HEAD / 2
    return Placed(0, 0, outer, centre, tuple(c._replace(x=c.x - x, y=c.y - y + HEAD / 2) for c in packed))


def draw(d: Drawing, c: Placed, x: float, y: float, scale: float, colour: str) -> None:
    x, y = x + c.x * scale, y + c.y * scale
    d.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{c.r * scale:.1f}" fill="{colour}" fill-opacity="0.11" '
                   f'stroke="{colour}" stroke-width="1.4"><title>{c.centre.n} {escape(title(c.centre.n))}</title></circle>')
    lift = (HEAD - c.r + 0.5) * scale if c.inside else 4
    d.text(x, y + lift, c.centre.n, 11 if not c.inside else 10.5, INK, 500)
    for inner in c.inside:
        draw(d, inner, x, y, scale, colour)


def caption(words: str, wide: int = 27) -> List[str]:
    lines = ['']
    for word in words.split():
        if lines[-1] and len(lines[-1]) + len(word) >= wide:
            lines.append('')
        lines[-1] = f'{lines[-1]} {word}'.strip()
    return lines if len(lines) < 4 else lines[:2] + [lines[2] + ' …']


def main() -> None:
    d = Drawing(TOP + 6 * HIGH + 34)
    d.text(40, 44, 'The 36 sequences of A Pattern Language as nested circles', 24, INK, 600, 'start')
    d.text(40, 72, 'Each pattern sits inside the nearest larger one that it helps to complete.', 15, anchor='start')
    x = 40
    for k, colour in KIND.items():
        d.parts.append(f'<circle cx="{x + 8}" cy="101" r="8" fill="{colour}" fill-opacity="0.2" '
                       f'stroke="{colour}" stroke-width="1.6"/>')
        d.text(x + 24, 106, f'{k}: {MEANS[k]}', 14, INK, anchor='start')
        x += 60 + 7.1 * len(f'{k}: {MEANS[k]}')
    for g in GROUPS:
        row, column = divmod(g.number - 1, ACROSS)
        x, y = LEFT + (column + 0.5) * WIDE, TOP + row * HIGH
        nesting = term(g.patterns)
        packed = pack([place(c) for c in nesting])
        bx, by, r = bound(packed)
        scale = min(1.0, (WIDE - 14) / (2 * r))
        for c in packed:
            draw(d, c, x - bx * scale, y + 90 - by * scale, scale, KIND[kind(matula(nesting))])
        for i, line in enumerate(caption(f'{g.number}. {g.heading}')):
            d.text(x, y + 196 + 14 * i, escape(line), 11.5, INK)
    d.save('apl-sequences.svg')


if __name__ == '__main__':
    main()
