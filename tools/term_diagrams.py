#!/usr/bin/env python3
"""
Draws any term in Campbell's style, from its nesting alone: the passive view and the active view.

    python3 tools/term_diagrams.py                     # Systems 4 to 10, into docs/figures/
    python3 tools/term_diagrams.py 7                   # one System
    python3 tools/term_diagrams.py '((5)4)(1)(2)(3)'   # one term, as SVG on standard output

The passive view is nested circles. An innermost circle has one size, and every other is as large as
what it holds needs. The active view is laid out by term_engine.py from parts of one size.
torch_nnn/interfaces.py says which relations there are. These files only place them.

Every figure is written at the same scale, so an interface is the same size in all of them.
"""

import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import List, NamedTuple, Optional, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import term_engine  # noqa: E402
from term_parts import DEFS, FONT, Drawing, n  # noqa: E402

from torch_nnn.interfaces import Centre, Term, groups, parse, write  # noqa: E402

SCALE = .34                      # pixels to one unit of a drawing
INNER, SLOT, RIM = 25.0, 17.0, 4.0      # an innermost circle, the room a number needs, and the space between circles
APART = 14.0                     # further between circles that do not face each other
SLIM = .92                       # circles inside the term are drawn a little taller than wide, as he draws them
LARGE = 1.3                      # the passive view beside the active one


# --- passive view -----------------------------------------------------------------------------

class Disc(NamedTuple):
    r: float
    x: float
    y: float
    label: str
    at: Tuple[float, float]      # where its number goes
    inside: Tuple['Disc', ...]


Spot = Tuple[float, float, float]


def pack(sizes: Sequence[float]) -> List[Spot]:
    """Circles as near together as they will go, in the order given. The first is on the left."""
    done: List[Spot] = []
    for r in sizes:
        if not done:
            spots = [(0.0, 0.0)]
        elif len(done) == 1:
            spots = [(done[0][2] + r + RIM, 0.0)]
        else:
            spots = []
            for i, (xa, ya, ra) in enumerate(done):
                for xb, yb, rb in done[:i]:
                    a, b, d = ra + r + RIM, rb + r + RIM, math.hypot(xb - xa, yb - ya)
                    if d < 1e-6 or d > a + b:
                        continue
                    along = (a * a - b * b + d * d) / (2 * d)
                    up = math.sqrt(max(a * a - along * along, 0))
                    ex, ey = (xb - xa) / d, (yb - ya) / d
                    spots += [(xa + ex * along - s * ey * up, ya + ey * along + s * ex * up) for s in (1, -1)]
        clear = [s for s in spots if all(math.hypot(s[0] - x, s[1] - y) >= q + r + RIM - 1e-6 for x, y, q in done)]
        weight = sum(q * q for _, _, q in done) or 1
        mx, my = sum(x * q * q for x, _, q in done) / weight, sum(y * q * q for _, y, q in done) / weight
        x, y = min(clear, key=lambda s: (round(math.hypot(s[0] - mx, s[1] - my), 3), s[1], s[0]))
        done.append((x, y, r))
    return done


def around(circles: Sequence[Spot]) -> Spot:
    """The circle round them all, close to the smallest."""
    x, y = sum(c[0] for c in circles) / len(circles), sum(c[1] for c in circles) / len(circles)
    if len(circles) == 1:
        return circles[0]
    step = .3
    for _ in range(220):
        fx, fy, _ = max(circles, key=lambda c: math.hypot(c[0] - x, c[1] - y) + c[2])
        x, y, step = x + (fx - x) * step, y + (fy - y) * step, step * .965
    return x, y, max(math.hypot(c[0] - x, c[1] - y) + c[2] for c in circles)


def settle(members: Sequence[Centre], number: bool) -> Tuple[float, Tuple[Disc, ...], Tuple[float, float]]:
    """The circles in one space, with room for the number of what they are in: size, circles, number."""
    discs = [disc(c) for c in members]
    if len(discs) == 1:                                      # one behind another, all touching on the left
        d = discs[0]
        r = d.r + SLOT + RIM / 2
        return r, (d._replace(x=d.r + RIM - r),), (r - SLOT - 2, 0.0)
    by = {c.n: d for c, d in zip(members, discs)}
    parts: List[Tuple[List[Disc], List[Spot]]] = []
    for g in groups(members):
        mine = [by[c.n] for c in sorted(g, key=term_engine.deeper)]
        if len(mine) == 3:                                   # a triad, the largest on the left
            mine.sort(key=lambda d: (-d.r, int(d.label)))
            spots = triad([d.r for d in mine])
        elif max(d.r for d in mine) > INNER:                 # facing
            spots = pack([d.r for d in mine])
        else:                                                # coalesced: one above the other
            mine.sort(key=lambda d: int(d.label))
            spots = [(0.0, -INNER - RIM / 2, INNER), (0.0, INNER + RIM / 2, INNER)]
        parts.append((mine, spots))
    discs, spots = beside(parts, 2 * SLOT + 2 if number and len(parts) == 2 and all(d.r == INNER for d in discs) and len(discs) == 4 else APART)
    everything = list(spots)
    if number:
        everything.append(pack_one(spots, SLOT))
    x, y, r = around(everything)
    placed = tuple(d._replace(x=px - x, y=py - y) for d, (px, py, _) in zip(discs, spots))
    return r + RIM + 1, placed, (everything[-1][0] - x, everything[-1][1] - y) if number else (0.0, 0.0)


def triad(sizes: Sequence[float], hold: float = 0) -> List[Spot]:
    """Three circles facing one another, round a middle of the size `hold`."""
    out = []
    for r, deg in zip(sizes, (180, -60, 60)):
        t = math.radians(deg)
        far = hold + r if hold else 0
        out.append((far * math.cos(t), far * math.sin(t), r))
    step = 2.0
    while any(math.hypot(a[0] - b[0], a[1] - b[1]) < a[2] + b[2] + RIM for i, a in enumerate(out) for b in out[:i]):
        out = [(x + step * math.cos(math.radians(d)), y + step * math.sin(math.radians(d)), r) for (x, y, r), d in zip(out, (180, -60, 60))]
    return out


def beside(parts: List[Tuple[List[Disc], List[Spot]]], gap: float) -> Tuple[List[Disc], List[Spot]]:
    """Groups in one space: what coalesces in the middle of a triad, anything else side by side."""
    three = [p for p in parts if len(p[0]) == 3]
    two = [p for p in parts if len(p[0]) == 2]
    free = [p for p in two if all(d.r == INNER for d in p[0])]
    if three and free:
        inner: List[Spot] = []
        for i, (_, s) in enumerate(free):
            inner += [(x + (i - (len(free) - 1) / 2) * (2 * INNER + RIM), y, r) for x, y, r in s]
        host = three[0]
        hold = math.hypot(max(abs(x) for x, _, _ in inner), INNER + RIM / 2) + INNER + RIM
        host[1][:] = triad([d.r for d in host[0]], hold)
        discs, spots = host[0] + [d for p in free for d in p[0]], host[1] + inner
        parts = [(discs, spots)] + three[1:] + [p for p in two if p not in free]
    def line_up(down: bool) -> List[Spot]:
        """The groups in a row, or one below another."""
        out: List[Spot] = []
        at = 0.0
        for _, spots in parts:
            i = 1 if down else 0
            low, high = min(s[i] - s[2] for s in spots), max(s[i] + s[2] for s in spots)
            mx, my, _ = around(spots)
            out += [(x - mx, at + y - low, r) if down else (at + x - low, y - my, r) for x, y, r in spots]
            at += high - low + gap
        return out
    ways = [line_up(False), line_up(True)] if len(parts) > 1 else [line_up(False)]
    return [d for discs, _ in parts for d in discs], min(ways, key=lambda w: round(around(w)[2]))


def pack_one(done: Sequence[Spot], r: float) -> Spot:
    """A place for one more small circle that lets the circle round everything stay smallest."""
    mx, my, _ = around(done)
    best = None
    if all(math.hypot(mx - a, my - b) >= c + r - .5 for a, b, c in done):
        return mx, my, r                                     # in the middle, if there is room
    for x, y, q in done:
        for i in range(24):
            t = math.pi * i / 12
            p = (x + (q + r) * math.cos(t), y + (q + r) * math.sin(t))
            if all(math.hypot(p[0] - a, p[1] - b) >= c + r - 1e-6 for a, b, c in done):
                far = around_fast([*done, (*p, r)])
                if best is None or far < best[0] - .5:
                    best = (far, p)
    assert best
    return (*best[1], r)


def around_fast(circles: Sequence[Spot]) -> float:
    x, y = sum(c[0] for c in circles) / len(circles), sum(c[1] for c in circles) / len(circles)
    step = .3
    for _ in range(30):
        fx, fy, _ = max(circles, key=lambda c: math.hypot(c[0] - x, c[1] - y) + c[2])
        x, y, step = x + (fx - x) * step, y + (fy - y) * step, step * .88
    return max(math.hypot(c[0] - x, c[1] - y) + c[2] for c in circles)


def disc(c: Centre) -> Disc:
    if not c.inside:
        return Disc(INNER, 0, 0, str(c.n), (0, 0), ())
    r, inside, at = settle(c.inside, True)
    return Disc(r, 0, 0, str(c.n), at, inside)


def passive(term: Term) -> Drawing:
    d = Drawing()
    k = LARGE

    def draw(c: Disc, x: float, y: float) -> None:
        d.add(f'<ellipse cx="{n(x * SLIM * k)}" cy="{n(y * k)}" rx="{n(c.r * SLIM * k)}" ry="{n(c.r * k)}" fill="#fff" stroke="#000" stroke-width="1.8"/>', 1)
        for i in c.inside:
            draw(i, x + i.x, y + i.y)
        d.add(f'<text x="{n((x + c.at[0]) * SLIM * k)}" y="{n((y + c.at[1] + 10.5) * k)}" text-anchor="middle" font-size="{n((30 if len(c.label) < 2 else 25) * k)}" {FONT}>{c.label}</text>', 2)
    if len(term) == 1:                                       # everything is in one circle: D is only the dark ring around it
        whole = disc(term[0])
        r = whole.r + 24
        draw(whole, 0, 0)
    else:
        size, inside, _ = settle(term, False)
        r = size + 14
        for i in inside:
            draw(i, i.x, i.y)
    r *= k
    d.add(f'<circle r="{n(r)}" fill="#808080" stroke="#000" stroke-width="2"/>', 0)
    d.reach((-r, -r), (r, r))
    return d


# --- a whole figure ---------------------------------------------------------------------------

def active(term: Term, lead: int = 1) -> Drawing:
    return term_engine.active(term, lead)


def figure(term: Term, title: str = '', lead: int = 1, bare: bool = False, act: Optional[Drawing] = None) -> str:
    """Title, passive view on the left and active view on the right, as Campbell sets them."""
    act, still = act or active(term, lead), passive(term)
    x0, y0, x1, y1 = act.box
    pad, seen, between = 26.0, still.box[2] - still.box[0], 60.0
    head = 56.0 if title else 0.0
    high = max(y1 - y0, seen)
    width = pad * 2 + seen + between + (x1 - x0)
    size = min(27.0, (width - 2 * pad) / (len(title) * .56)) if title else 27.0
    height = high + head + 2 * pad
    mid = head + pad + high / 2
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(width * SCALE)}" height="{n(height * SCALE)}" viewBox="0 0 {n(width)} {n(height)}" role="img">',
             f'<title>{title or write(term)}</title>', DEFS]
    if not bare:
        parts.append('<rect width="100%" height="100%" fill="#fff"/>')
    if title:
        parts.append(f'<text x="{n(width / 2)}" y="38" text-anchor="middle" font-size="{n(size)}" {FONT}>{title}</text>')
    parts.append(f'<g transform="translate({n(pad + seen / 2)} {n(mid)})">{still.body()}</g>')
    parts.append(f'<g transform="translate({n(pad + seen + between - x0)} {n(mid - (y0 + y1) / 2)})">{act.body()}</g>')
    return '\n'.join(parts + ['</svg>']) + '\n'


def main() -> None:
    from torch_nnn import system4_terms, system5_terms, system6_terms, system7_terms, system8_terms, system9_terms, system10_terms
    known = {'4': system4_terms, '5': system5_terms, '6': system6_terms, '7': system7_terms, '8': system8_terms, '9': system9_terms,
             '10': system10_terms}
    asked = sys.argv[1:]
    if asked and not all(a in known for a in asked):
        for text in asked:
            sys.stdout.write(figure(parse(text)))
        return
    for system in asked or known:
        folder = os.path.join(HERE, '..', 'docs', 'figures', f'system{system}')
        os.makedirs(folder, exist_ok=True)
        name = system7_terms.title if int(system) > 6 else lambda e: e.name
        found = known[system].ENTRIES
        with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
            for e, svg in zip(found, pool.map(figure, [e.term for e in found], [f'{e.code} {name(e)}' for e in found], chunksize=8)):
                with open(os.path.join(folder, f'{e.code}.svg'), 'w', encoding='utf-8') as f:
                    f.write(svg)


if __name__ == '__main__':
    main()
