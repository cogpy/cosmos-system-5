"""
Layouts that only System 6 needs, built from the parts in term_diagrams.py.

Campbell drew no System 6 term. These carry his System 4 and 5 arrangements one step on:

    Answer       a wall that faces a further centre: the lines that would leave to D go
                 into that centre instead, and its own line comes back
    behind       a ring that holds a whole arrangement of its own
    over_pair    two pairs apart, when the first is more than one wall and one centre
"""

import math
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

from term_diagrams import (FADE_DOWN, FADE_UP, GAP, H, INK, SOFT, W, YC, Drawing, Point, Row, Triad, bezier, chain_of, corner,
                           draw_five, draw_pairs, draw_row, draw_stack_row, half_loops, n, paths, polar, ring_levels, walk)
from torch_nnn.interfaces import Analysis, Centre

FLOOR = 132.0      # height of an interface seen from above


def route(d: Drawing, pts: Sequence[Point], label: str = '', on: Tuple[int, float] = (1, .5), r: float = 70, heads: Sequence[float] = (.5,),
          color: str = INK, dash: bool = False, layer: float = 0, size: float = 1.0) -> None:
    """A return line: straight runs with round corners. The label sits on run `on[0]`, `on[1]` of the way along."""
    curve, runs = [], []
    here = pts[0]
    for i in range(1, len(pts)):
        a, b = pts[i - 1], pts[i]
        length = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        cut = 0.0
        if i < len(pts) - 1:
            c = pts[i + 1]
            cut = min(r, length * .5, math.hypot(c[0] - b[0], c[1] - b[1]) * .5)
        stop = (b[0] - (b[0] - a[0]) / length * cut, b[1] - (b[1] - a[1]) / length * cut)
        curve.append((here, here, stop, stop))
        runs.append((a, b))
        here = stop
        if cut:
            m = math.hypot(c[0] - b[0], c[1] - b[1]) or 1.0
            go = (b[0] + (c[0] - b[0]) / m * cut, b[1] + (c[1] - b[1]) / m * cut)
            k = .55
            curve.append((here, (here[0] + (b[0] - here[0]) * k, here[1] + (b[1] - here[1]) * k), (go[0] + (b[0] - go[0]) * k, go[1] + (b[1] - go[1]) * k), go))
            here = go
    d.curve(curve, color=color, dash=dash, heads=heads, layer=layer, size=size)
    if label:
        a, b = runs[on[0]]
        d.tag(a[0] + (b[0] - a[0]) * on[1], a[1] + (b[1] - a[1]) * on[1], label)


def embed(d: Drawing, sub: Drawing, dx: float, dy: float, k: float = 1.0) -> None:
    """Sets one drawing inside another."""
    for layer, parts in sub.layers.items():
        d.add(f'<g transform="translate({n(dx)} {n(dy)}) scale({n(k) if k == 1 else f"{k:.3f}"})">' + ''.join(parts) + '</g>', layer)
    d.reach((dx + sub.box[0] * k, dy + sub.box[1] * k), (dx + sub.box[2] * k, dy + sub.box[3] * k))


class Home(NamedTuple):
    """Where a return line meets the L0 it belongs to, and from which way it comes in."""
    x: float
    y: float
    way: str           # left, right, top, bottom


class Line(NamedTuple):
    x: float
    home: Home
    label: str
    into: bool         # the light goes into the arrangement, not out of it


def returns(d: Drawing, base: float, lines: Sequence[Line], left: float, right: float) -> None:
    """From below everything round to each L0, without crossing one another."""
    for side in (-1, 1):
        mine = [w for w in lines if (w.home.way == 'right') == (side > 0)]
        mine.sort(key=lambda w: w.x * side, reverse=True)                  # the nearest to its side runs inside
        for i, w in enumerate(mine):
            deep, wide = base + 46 + 34 * i, (right if side > 0 else left) + side * 50 * i
            if w.home.way == 'bottom':
                pts = [(w.x, base), (w.x, deep), (w.home.x, deep), (w.home.x, w.home.y)]
            elif w.home.way == 'top':
                high = w.home.y - 118 - 40 * i
                pts = [(w.x, base), (w.x, deep), (wide, deep), (wide, high), (w.home.x, high), (w.home.x, w.home.y)]
            else:
                pts = [(w.x, base), (w.x, deep), (wide, deep), (wide, w.home.y), (w.home.x, w.home.y)]
            at = 1 - (.16 + .19 * i) if w.home.way != 'bottom' else .5
            runs = [math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:])]
            share = (runs[0] + runs[1] * .5) / sum(runs)                  # the arrowhead goes on the run along the bottom
            share = 1 - share if w.into else share
            run = 2
            if w.into:
                pts = pts[::-1]
                run, at = len(pts) - 2 - run, 1 - at
            route(d, pts, w.label, (run, at), r=62, heads=(share, 1) if w.into else (share,), color=INK if w.into else SOFT)


class Answer:
    """
    Centres outside the last wall that face it, innermost first; or with `around`, that
    facing pair is itself inside one more centre and every L0 projects out through it.
    """

    def __init__(self, a: Analysis, partner: List[int], around: Sequence[int] = ()) -> None:
        self.a, self.partner, self.around = a, partner, list(around)
        self.stack: Optional[float] = None

    def _floors(self, d: Drawing, mid: float, y0: float, walls: Sequence[int], wide: float, gap: float) -> Tuple[float, float]:
        for i, k in enumerate(walls):
            d.floor(mid, y0 + i * FLOOR, k, w=wide)
        y1 = y0 + len(walls) * FLOOR + gap
        for i, k in enumerate(self.partner[::-1]):
            d.floor(mid, y1 + i * FLOOR, k, 'u', w=wide)
        return y1, y1 + len(self.partner) * FLOOR

    def _down(self, d: Drawing, x: float, y0: float, walls: Sequence[int], y1: float) -> None:
        for i in range(len(walls) - 1):
            d.line((x, y0 + i * FLOOR + 44), (x, y0 + (i + 1) * FLOOR), size=.8)
        d.line((x, y0 + (len(walls) - 1) * FLOOR + 44), (x, y1 + 86), size=.8)
        for i in range(1, len(self.partner)):
            d.line((x, y1 + i * FLOOR), (x, y1 + i * FLOOR + 86), size=.8)

    def _up(self, d: Drawing, x: float, y0: float, walls: Sequence[int], y1: float) -> None:
        for i in range(len(self.partner) - 1, 0, -1):
            d.line((x, y1 + i * FLOOR + 86), (x, y1 + i * FLOOR), size=.8)
        d.line((x, y1 + 86), (x, y0 + (len(walls) - 1) * FLOOR + 44), size=.8)
        for i in range(len(walls) - 1, 0, -1):
            d.line((x, y0 + i * FLOOR), (x, y0 + (i - 1) * FLOOR + 44), size=.8)

    def _projections(self, d: Drawing, outs: Dict[float, Tuple[int, ...]], own: float, y0: float, walls: Sequence[int], y1: float,
                     px: float, name: Dict) -> None:
        """The facing pair is inside `around`: each L0 also goes out between the two and through a plate to the right."""
        low = y0 + len(walls) * FLOOR
        top = (low + y1) / 2 - H / 2
        for i, k in enumerate(self.around):
            d.plate(px + i * W, top, k, 'r', front=i == len(self.around) - 1)
        ys = {}
        order = sorted(outs, reverse=True)
        for i, x in enumerate(order):
            ys[x] = low + 26 + 32 * i
        def out(x: float, y: float, label: str) -> None:
            route(d, [(x, y - 24), (x, y), (px, y)], r=18, heads=(), layer=4)
            hole = px + .49 * W - 24
            d.line((hole, y), (px + len(self.around) * W + 54, y), size=.8)
            d.text(px + len(self.around) * W + 84, y, 'P', 24, label[1:])
        for x, seq in outs.items():
            out(x, ys[x], name[(*seq, *walls, *self.around)])
        y = low + 26 + 32 * len(order)
        route(d, [(own, y + 24), (own, y), (px, y)], r=18, heads=(), layer=4)
        d.text(px + len(self.around) * W + 84, y, 'P', 24, name[(*self.partner, *self.around)][1:])
        d.level(px + len(self.around) * W + 40, top + H + 14, 'D')

    def draw(self, d: Drawing, row: Row, walls: Sequence[int], ways: Sequence[Tuple[Sequence[int], float, str]], name: Dict) -> None:
        """Under a row of plates: the lines turn down in the gap."""
        into = next(r for r in self.a.relations if r.path[0] == self.partner[0] and r.kind == 'whole')
        to = into.path[-1]
        joined = row.gap0 == row.gap1
        side = 'r' if to in row.right else 'l'
        y_in = YC - 12 if self.stack is not None else YC - 32 if joined else YC + 16
        items = [(y, s, seq, False) for seq, y, s in ways] + [(y_in, side, None, True)]
        order = sorted((i for i in items if i[1] == 'l'), key=lambda i: -i[0]) + sorted((i for i in items if i[1] == 'r'), key=lambda i: i[0])
        mid = (row.gap0 + row.gap1) / 2
        step = 26 if not joined else 22
        xs = [mid + (i - (len(order) - 1) / 2) * step for i in range(len(order))]
        y0, wide = H + 46.0, 300.0
        y1, base = self._floors(d, mid, y0, walls, wide, 118 if self.around else 16)
        lines, outs = [], {}
        for x, (y, s, seq, coming) in zip(xs, order):
            e = 1 if s == 'l' else -1
            chain = row.left if s == 'l' else row.right
            h = row.hole(chain[-1]) - e * 24
            route(d, [(h, y), (x, y), (x, y0)][::-1 if coming else 1], r=24, heads=(1,) if coming else (), layer=4, size=.8)
            if coming:
                row.through(chain[::-1], y)
                self._up(d, x, y0, walls, y1)
                if self.stack is not None and to not in row.at:
                    up = -1 if to == min(k for k in into.path if k not in row.at and k not in walls and k not in self.partner) else 1
                    hole = YC + up * 57
                    d.line((0, y), (self.stack + 80, y + (hole - y) * .4), (self.stack + 30, hole + 8), heads=(1,), size=.8)
                    home = Home(self.stack - 28, YC - 117, 'top')
                else:
                    home = Home(0.0 if s == 'l' else row.end, y, 'left' if s == 'l' else 'right')
                lines.append(Line(x, home, into.label, True))
                continue
            row.through([k for k in seq if k in row.at], y, head=False)
            self._down(d, x, y0, walls, y1)
            outs[x] = tuple(seq)
            if self.stack is not None and s == 'l':
                first = seq[0] == ways[0][0][0]
                home = Home(self.stack - 44, YC - 117, 'top') if first else Home(self.stack - 70, YC + 117, 'bottom')
            else:
                home = Home(0.0 if s == 'l' else row.end, y, 'left' if s == 'l' else 'right')
            lines.append(Line(x, home, name[(*seq, *walls, *self.partner[::-1])], False))
        far = 152.0 if joined else 130.0
        returns(d, base, lines, (self.stack - 200 if self.stack is not None else -far), row.end + (196 if self.stack is not None else far))
        if self.around:
            self._projections(d, outs, next(w.x for w in lines if w.into), y0, walls, y1, row.end + far + 50 * sum(w.home.way == 'right' for w in lines) + 14, name)
        row.levels(enclosed=not joined, above=joined) if self.stack is None else None
        d.level(mid - wide / 2 - 34, y0 + len(walls) * FLOOR + 8, 'D' if not self.around else '1')
        d.level(mid + wide / 2 + 24, base + 6, '0')

    def under_pairs(self, d: Drawing, a: Analysis, rows: List[Tuple[int, int]], end: float) -> None:
        """Under two coalesced pairs: their four lines are already drawn as far as `end`."""
        name = paths(a)
        into = next(r for r in a.relations if r.path[0] == self.partner[0])
        walls = into.path[len(self.partner):-1][::-1]
        y0 = end - len(walls) * FLOOR
        y1, base = self._floors(d, 0, y0, [], 262, len(walls) * FLOOR + 16)
        lines = []
        for x, k, home in ((-54, rows[0][0], Home(-130, -78, 'left')), (-22, rows[1][0], Home(-130, 78, 'left')),
                           (22, rows[1][1], Home(130, 78, 'right')), (54, rows[0][1], Home(130, -78, 'right'))):
            self._down(d, x, y0, walls, y1)
            lines.append(Line(x, home, name[(k, *walls, *self.partner[::-1])], False))
        self._up(d, 0, y0, walls, y1)
        right = into.path[-1] == rows[0][1]
        s = 1 if right else -1
        d.line((0, y0), (0, 170), (s * 12, 40), (s * 40, -40), (s * 58, -62), heads=(1,), size=.8)
        lines.append(Line(2 * s, Home(s * 130, -64, 'right' if right else 'left'), into.label, True))
        returns(d, base, lines, -352, 352)
        d.level(-164, end + 8, 'D')
        d.level(168, base + 6, '0')


def triad_out(d: Drawing, a: Analysis, members: Sequence[Centre], walls: List[int], partner: List[int], around: Sequence[int] = ()) -> None:
    """A triad inside walls that face a further centre, to the right."""
    name = paths(a)
    by = {c.n: c for c in members}
    held = sorted((c for c in members if c.inside), key=lambda c: -max(k.n for k in walk(c)))
    left = held[0].n if held else max(by)
    into = next(r for r in a.relations if r.path[0] == partner[0] and r.kind == 'whole')
    top, low = sorted((k for k in by if k != left), key=lambda k: (into.path[-1] not in [c.n for c in walk(by[k])], k))
    t = Triad(d, by, {left: 180.0, top: -60.0, low: 60.0})
    joined = any(r.kind == 'coalescence' for r in a.relations)
    x0 = 336.0
    for i, k in enumerate(walls):
        last = i == len(walls) - 1
        d.plate(x0 + i * W, -H / 2, k, 'r', front=last, layer=1.6 if joined and last else 1, book=joined and last)
    x1 = x0 + len(walls) * W + (0 if joined else 150 if around else GAP)
    for i, k in reversed(list(enumerate(partner[::-1]))):
        d.plate(x1 + i * W, -H / 2, k, 'l', front=i == 0, layer=1.6 if joined and i == 0 else 1, book=joined and i == 0)
    end = x1 + len(partner) * W
    holes = [x0 + (i + .49) * W for i in range(len(walls))]
    facing = [x1 + (i + .51) * W for i in range(len(partner))]
    out = {k: next(w for w in ([c.n for c in chain_of(by[k])][::-1],)) for k in by}
    rows = {left: -12.0, top: -38.0, low: 34.0} if joined else {left: 0.0, top: -28.0, low: 28.0}
    coming = -64.0 if joined else -56.0

    def run(y: float, back: bool = False) -> None:
        stops = [(holes[i] - 24, x0 + (i + 1) * W) for i in range(len(walls) - 1)] + [(holes[-1] - 24, facing[0] + 22)]
        stops += [(x1 + i * W, facing[i] + 22) for i in range(1, len(partner))]
        for p, q in stops:
            d.line((q, y), (p, y), size=.8) if back else d.line((p, y), (q, y), size=.8)
    for k, y in rows.items():
        m = t.mouth(k)
        d.line(m, (x0, y), heads=(), layer=3) if k == left else corner(d, m, y, x0)
        run(y)
    run(coming, back=True)
    m = t.mouth(top if into.path[-1] in [c.n for c in walk(by[top])] else left)
    d.line((x0, coming), (m[0] + 120, coming), (m[0] + 60, coming - 14), (m[0] + 34, m[1] + 24), heads=(1,), size=.8)

    # What a held ring says to the others inside the walls.
    tail = tuple(walls) + tuple(partner[::-1])
    inner = [r for r in a.relations if r.kind == 'whole' and walls[0] not in r.path]
    b0, b1, b2 = t.back[top], t.back[low], t.back[left]
    for r in inner:
        t.extra(left, r.path[-1])
        route(d, [b0, (b0[0] - 6, b0[1] - 70), (b2[0] - 34, b0[1] - 70), (b2[0] - 34, -18), (b2[0], -18)], r.label, (2, .4), r=80, color=FADE_UP)
    # Returns: over the top for the upper ring, under for the other two.
    lift = 60 if inner else 0
    deep = 176 if around else 0
    label = {k: name[tuple(out[k]) + tail] for k in by}
    route(d, [(end, rows[top]), (end + 76, rows[top]), (end + 76, -312 - lift), (b0[0] + 14, -312 - lift), (b0[0] + 14, b0[1] + 9)], label[top], (2, .24), color=SOFT, heads=(.55,))
    route(d, [(b0[0] - 2, b0[1]), (b0[0] - 2, -360 - lift), (end + 128, -360 - lift), (end + 128, coming), (end, coming)], into.label, (1, .82), heads=(.36, 1))
    route(d, [(end, rows[low]), (end + 76, rows[low]), (end + 76, 312 + deep), (b1[0] + 14, 312 + deep), (b1[0] + 14, b1[1] - 9)], label[low], (2, .72 if around else .3), color=SOFT, heads=(.55,))
    route(d, [(end, rows[left]), (end + 128, rows[left]), (end + 128, 366 + deep), (b2[0] - 92, 366 + deep), (b2[0] - 92, 12), (b2[0], 12)], label[left], (2, .72), color=SOFT, heads=(.5,))
    if joined:
        wall, near = walls[-1], partner[-1]
        seam = x0 + len(walls) * W
        d.double((holes[-1] - 24, 8), (facing[0] + 24, 8))
        sub = Drawing()
        half_loops(sub, 0, name[(near, wall)], name[(wall, near)], 0)
        embed(d, sub, seam, -YC)
        d.line((x1 + W, 12), (facing[1] + 22, 12), size=.8)
        route(d, [(end, 12), (end + 34, 12), (end + 34, 196), (seam - W - 34, 196), (seam - W - 34, 30), (seam - W, 30)], name[(wall, *partner[::-1])], (2, .22), r=44, color=SOFT, layer=1.5, heads=(.5,))
        edge = x1 + W
        for k, y in ((top, -8.0), (left, 6.0), (low, 14.0)):
            m = t.mouth(k)
            d.line((x0, y), (m[0] + 130, y * 1.2), (m[0] + (40 if k != left else 70), (m[1] * .72 if k != left else 8)), (m[0] + (22 if k != left else 8), m[1] * .94 if k != left else 8), heads=(1,), color=SOFT, size=.7, width=2.6)
        route(d, [(b0[0] + 26, b0[1] + 8), (b0[0] + 26, -262), (edge + 26, -262), (edge + 26, -86), (edge, -86)], name[(near, wall, top)], (1, .5), r=50, color=SOFT, layer=1.5, heads=(.8,))
        route(d, [(b1[0] + 26, b1[1] - 8), (b1[0] + 26, 262), (edge + 26, 262), (edge + 26, 92), (edge, 92)], name[(near, wall, low)], (1, .3), r=50, color=SOFT, layer=1.5, heads=(.8,))
        route(d, [(b2[0], 30), (b2[0] - 130, 30), (b2[0] - 130, 420), (edge - 22, 420), (edge - 22, 104)], name[(near, wall, left)], (2, .5), r=70, color=SOFT, layer=0, heads=(.35,))
    if around:
        mid = (x0 + len(walls) * W + x1) / 2
        y0 = H / 2 + 46
        xs = [mid + (i - 1.5) * 28 for i in range(4)]
        for x, k in zip(xs, (low, left, top)):
            route(d, [(x - 24, rows[k]), (x, rows[k]), (x, y0)], r=20, heads=(), layer=4)
        route(d, [(xs[3] + 24, coming), (xs[3], coming), (xs[3], y0)], r=20, heads=(), layer=4)
        for i, k in enumerate(around):
            d.floor(mid, y0 + i * FLOOR, k)
        bottom = y0 + FLOOR * len(around)
        for x, k in zip(xs, (low, left, top, partner[0])):
            d.line((x, bottom - FLOOR + 44), (x, bottom + 54), size=.8)
            seq = tuple(out[k]) + tuple(walls) if k in by else (k,)
            d.text(x, bottom + 76, 'P', 22, name[seq + tuple(around)][1:])
        d.level(xs[3] + 50, bottom + 24, 'D')
    ring_levels(d, t)
    for i in range(len(walls)):
        d.level(x0 + i * W - (34 if i else 10), H / 2 + 22, str(i + 1))
    if not joined and not around:
        d.level((x0 + len(walls) * W + x1) / 2, H / 2 + 20, 'D')
    d.level(end + 44, 100, '0')


def triad_walls(d: Drawing, a: Analysis, members: Sequence[Centre], walls: List[int]) -> None:
    """A triad inside walls when one ring holds a chain, or two rings hold something."""
    by = {c.n: c for c in members}
    held = sorted((c for c in members if c.inside), key=lambda c: -max(k.n for k in walk(c)))
    wholes = [r for r in a.relations if r.kind == 'whole']
    left = held[0].n
    rest = [k for k in sorted(by) if k != left]
    first = held[1].n if len(held) > 1 else next(k for k in rest if k in wholes[0].path)
    where = {left: 180.0, first: -60.0, next(k for k in rest if k != first): 60.0}
    t = Triad(d, by, where)
    b, q = t.back[first], t.back[left]
    for i, r in enumerate(wholes):
        outward = r.path[-1] in [c.n for c in walk(by[first])]
        t.extra(left, first) if outward else t.extra(first, left)
        high = min(b[1] - 70, -330) - 52 * i
        pts = [(b[0] + 6 + 14 * i, b[1] + 4 + 8 * i), (b[0] + 6 + 14 * i, high), (q[0] - 40 - 44 * i, high), (q[0] - 40 - 44 * i, -14 - 8 * i), (q[0], -14 - 8 * i)]
        route(d, pts if outward else pts[::-1], r.label, (2, .22 + .3 * i) if outward else (1, .78 - .3 * i), r=70, color=FADE_UP if i == 0 else INK)
    out_plates(d, a, t, by, walls)
    ring_levels(d, t)


def out_plates(d: Drawing, a: Analysis, t: Triad, by: Dict[int, Centre], walls: Sequence[int], trunk: Sequence[Tuple[float, float]] = ()) -> None:
    """Every ring's lines out to the right, through the walls to D."""
    x0 = 336.0
    for i, k in enumerate(walls):
        d.plate(x0 + i * W, -H / 2, k, 'r', front=i == len(walls) - 1)
    end = x0 + len(walls) * W
    left = next(k for k, deg in t.where.items() if deg == 180.0)
    lines = [(k, {180.0: 0.0, -60.0: -30.0, 60.0: 30.0}[deg]) for k, deg in t.where.items()]
    if trunk:
        lines = [(k, y * 1.5) for k, y in lines if k != left] + [(left, y) for _, y in trunk]
    for k, y in lines:
        m = t.mouth(k)
        d.line(m if k != left else (m[0], y), (x0, y), heads=(), layer=3) if k == left else corner(d, m, y, x0)
        for i in range(len(walls)):
            d.line((x0 + (i + .49) * W - 24, y), (end + 58 if i == len(walls) - 1 else x0 + (i + 1) * W, y), size=.8)
    for r in a.relations:
        if r.kind != 'projection':
            continue
        k = next(k for k in by if k in r.path)
        y = next(y for j, y in lines if j == k)
        if trunk and k == left:
            y = next(y for s, y in trunk if s == r.path[0])
        d.text(end + 84, y, 'P', 26, r.label[1:])
    for i in range(len(walls)):
        d.level(x0 + i * W - (34 if i else 10), H / 2 + 22, str(i + 1))
    d.level(end + 40, H / 2 - 20, 'D')


def held_triad(d: Drawing, a: Analysis, members: Sequence[Centre], walls: List[int]) -> None:
    """One ring holds a whole arrangement: a coalesced pair, a triad, or two centres that face each other."""
    by = {c.n: c for c in members}
    big = max((c for c in members if c.inside), key=lambda c: (len(chain_of(c)[-1].inside), len(walk(c))))
    chain = chain_of(big)
    core = chain[-1].inside
    others = sorted((c for c in members if c is not big), key=lambda c: c.n)
    wholes = [r for r in a.relations if r.kind == 'whole' and r.path[0] in [c.n for c in walk(big)] and any(o.n in r.path for o in others)]
    pair = sorted(core, key=lambda c: c.n) if len(core) == 2 and all(not c.inside for c in core) else None
    first = pair[0].n if pair else 1
    top = next((o.n for r in wholes for o in others if r.path[0] == first and o.n in r.path), others[0].n)
    low = next(o.n for o in others if o.n != top)
    plates = [c.n for c in chain[1:]]
    stand = Centre(big.n, (Centre(plates[0]),)) if plates else Centre(big.n)
    shown = {big.n: stand, top: by[top], low: by[low]}
    t = Triad(d, shown, {big.n: 180.0, top: -60.0, low: 60.0})
    back = t.back[big.n][0]

    if pair:
        x = back - 232
        d.stack(x, 0, pair[0].n, pair[1].n)
        homes = {pair[0].n: Home(x - 6, -117, 'top'), pair[1].n: Home(x + 16, 117, 'bottom')}
        trunk = [(pair[0].n, -20.0), (pair[1].n, 20.0)]
        for s, (k, y) in zip((-1, 1), trunk):
            d.line((x + 10, s * 117), (x + 34, s * 166), (x + 96, s * 178), (x + 150, s * 132), (x + 166, s * 70), (back, y), heads=(.62,), layer=0)
        for w, up in ((210, False), (192, True)):
            pts = [(x - 14, -117), (x - 60, -178), (x - w * .62, -170), (x - w + 8, -90), (x - w, 0)]
            pts += [(px, -py) for px, py in pts[-2::-1]]
            d.line(*(pts[::-1] if up else pts), heads=(.55,), color='#555', layer=0)
        d.level(x - 150, 0, '1')
        d.level(x - 100, -146, '0')
        d.level(x - 100, 146, '0')
        far = x - 236
    elif len(core) == 3:
        sub = Drawing()
        ks = sorted(c.n for c in core)
        small = Triad(sub, {c.n: c for c in core}, {ks[2]: 180.0, ks[0]: -60.0, ks[1]: 60.0})
        ring_levels(sub, small)
        k = .74
        cx = back - 330
        embed(d, sub, cx, 0, k)
        trunk = [(ks[0], -22.0), (ks[2], 0.0), (ks[1], 22.0)]
        for key, y in trunk:
            m = small.mouth(key)
            m = (cx + m[0] * k, m[1] * k)
            d.line(m, (back, y), heads=(), layer=3) if y == 0 else corner(d, m, y, back)
        homes = {ks[0]: Home(cx + small.back[ks[0]][0] * k, small.back[ks[0]][1] * k, 'top'), ks[1]: Home(cx + small.back[ks[1]][0] * k, small.back[ks[1]][1] * k, 'bottom'),
                 ks[2]: Home(cx + small.back[ks[2]][0] * k, 0, 'left')}
        far = cx - 330
    else:
        p, q = sorted(core, key=lambda c: -len(chain_of(c)))
        sub = Drawing()
        left, right = [c.n for c in chain_of(p)][::-1], [c.n for c in chain_of(q)][::-1]
        name = paths(a)
        row = Row(sub, left, right, gap=110)
        there, home = tuple(left + right[::-1]), tuple(right + left[::-1])
        row.through(there, YC - 42)
        row.through(home, YC + 42)
        row.over(YC - 42, name[there], up=True)
        row.over(YC + 42, name[home], up=False)
        row.levels(enclosed=True)
        k = .8
        dx, dy = back - 170 - row.end * k, -(H + 200) * k
        mid = (row.gap0 + row.gap1) / 2
        trunk = [(left[0], 16.0), (right[0], -16.0)]
        for (key, y), sx, seq, yy in zip(trunk, (mid - 14, mid + 14), (left, right), (YC, YC)):
            row.through(seq, yy, head=False)
            e = 1 if seq is left else -1
            route(sub, [(row.hole(seq[-1]) - e * 24, yy), (sx, yy), (sx, (y - dy) / k), ((back - dx) / k, (y - dy) / k)], r=26, heads=(), layer=4)
        embed(d, sub, dx, dy, k)
        homes = {left[0]: Home(dx, dy + YC * k, 'left'), right[0]: Home(dx + row.end * k, dy + YC * k, 'right')}
        far = dx - 150

    if not pair and not plates:
        for _, y in trunk:
            d.line((back - 34, y), (back + 4, y), size=.7, layer=3)
    seen: Dict[str, int] = {}
    for r in wholes:
        goal = next(o.n for o in others if o.n in r.path)
        t.extra(big.n, goal)
        b = t.back[goal]
        home = homes[r.path[0]]
        s = -1 if goal == top else 1
        i = seen[str(s)] = seen.get(str(s), -1) + 1
        shift = b[0] + 16 * i
        b = (b[0], b[1] - s * 9 * i)
        if home.way == 'right':
            pts = [(shift, b[1]), (shift, s * (330 + 50 * i)), (home.x + 90, s * (330 + 50 * i)), (home.x + 90, home.y), (home.x, home.y)]
            pts = [(shift, b[1]), (shift, -(330 + 50 * i)), (home.x + 40, -(330 + 50 * i)), (home.x + 40, home.y), (home.x, home.y)] if s < 0 else pts
        elif (home.way == 'top') == (s < 0) and home.way in ('top', 'bottom'):
            pts = [(shift, b[1]), (shift, s * (330 + 50 * i)), (home.x, s * (330 + 50 * i)), (home.x, home.y)]
        elif home.way == 'left':
            pts = [(shift, b[1]), (shift, s * (330 + 50 * i)), (far + 60, s * (330 + 50 * i)), (far + 60, home.y), (home.x, home.y)]
        else:
            pts = [(shift, b[1]), (shift, s * (330 + 50 * i)), (far, s * (330 + 50 * i)), (far, -s * 250), (home.x - 10, -s * 250), (home.x - 10, home.y)]
        route(d, pts, r.label, (1, .3 + .5 * i), r=80, heads=(.45,), color=SOFT if i else INK)
    for r in a.relations:                                  # what a second ring's content answers
        if r.kind == 'whole' and r.path[0] in [c.n for o in others for c in o.inside]:
            goal = next(o.n for o in others if o.n in r.path)
            t.extra(goal, big.n)
            b, home = t.back[goal], homes[r.path[-1]]
            s = -1 if goal == top else 1
            if (home.way == 'top') == (s < 0):
                pts = [(home.x - 14, home.y), (home.x - 14, s * 440), (b[0] - 16, s * 440), (b[0] - 16, b[1])]
                on = (1, .5)
            else:
                pts = [(home.x - 16, home.y), (home.x - 16, -s * 250), (far - 10, -s * 250), (far - 10, s * 440), (b[0] + 34, s * 440), (b[0] + 34, b[1])]
                on = (3, .5)
            route(d, pts, r.label, on, r=70, heads=(.5, 1))
            if pair:
                up = -1 if home.way == 'top' else 1
                d.line((back, up * 2), (back - 74, up * 14), (homes[r.path[-1]].x + 36, up * 50), heads=(1,), size=.8, layer=4)
    if a.images:
        d.image(-30, 0, 34, 150)
        d.line((-30, -204), (-30, -154), size=.6, width=2.4)
        d.text(-76, -220, 'Virtual Image?', 21)
    if walls:
        out_plates(d, a, t, by, walls, trunk)
    else:
        d.level(38 if a.images else 0, 14, 'D')
    for k, deg in t.where.items():
        if k == big.n:
            d.level(t.back[k][0] + (52 if plates else 0), 96 if not plates else 132, str(len(chain) if pair is None or plates else 1))
        elif shown[k].inside:
            bx, by_ = t.back[k]
            d.level(bx + 62, by_ + (30 if deg > 0 else -30), '0')
        else:
            d.level(206, 216 * (1 if deg > 0 else -1), '0')


def three_held(d: Drawing, a: Analysis, members: Sequence[Centre]) -> None:
    """Three rings, each holding one centre: every two answer each other."""
    by = {c.n: c for c in members}
    order = sorted(by, key=lambda k: -max(c.n for c in walk(by[k])))
    low, left, right = order
    t = Triad(d, by, {left: -150.0, right: -30.0, low: 90.0})
    d.level(0, 14, 'D')
    done: Dict[frozenset, int] = {}
    for r in a.relations:
        if r.kind != 'whole':
            continue
        p, q = (next(k for k in by if any(c.n == end for c in walk(by[k]))) for end in (r.path[0], r.path[-1]))
        t.extra(p, q)
        i = done[frozenset((p, q))] = done.get(frozenset((p, q)), -1) + 1
        da, db = t.where[q], t.where[p]
        turn = (db - da) % 360
        turn = turn - 360 if turn > 180 else turn
        e = 1 if turn > 0 else -1
        far = 640 + 92 * i
        start, stop = t.back[q], t.back[p]
        seg = (polar(math.hypot(*start), da + e * (3 + 3 * i)), polar(far, da + e * 24), polar(far, db - e * 24), polar(math.hypot(*stop), db - e * (3 + 3 * i)))
        d.line(*[bezier(seg, j / 14) for j in range(15)], heads=(.62,), color=SOFT if i else INK, layer=0)
        d.tag(*bezier(seg, .34 if i else .5), r.label)
    ring_levels(d, t)


def over_pair(d: Drawing, a: Analysis, upper: Tuple[Centre, Centre], pair: Tuple[int, int], walls: List[int]) -> None:
    """Two pairs apart: the upper one faces across at least one wall, the lower one is coalesced and joins its two ends."""
    name = paths(a)
    x, y = sorted(upper, key=lambda c: (-len(chain_of(c)[-1].inside), -len(chain_of(c)), -max(k.n for k in walk(c))))
    left, right = [c.n for c in chain_of(x)][::-1], [c.n for c in chain_of(y)][::-1]
    deep = chain_of(x)[-1].inside
    joined = any(r.kind == 'coalescence' for r in a.relations)
    if deep:
        draw_stack_row(d, a, sorted(c.n for c in deep), left, right, [])
        ends = (Home(-196, YC - 117, 'top'), Home(len(left) * W + GAP + len(right) * W, YC + 74, 'right'))
        lo, hi, floor_y = -186 - 180.0, ends[1].x + 176, YC + 250
        gap0 = len(left) * W
    else:
        row = draw_row(d, a, left, right, [])
        gap0, end = row.gap0, row.end
        ends = (Home(0, YC + (0 if not joined else 4), 'left'), Home(end, YC + (0 if not joined else 4), 'right'))
        lo, hi, floor_y = -(170.0 if joined else 134.0), end + (170 if joined else 134), H + (150 if joined else 92)
    if a.images and not joined:
        ix = gap0 + (GAP / 2 if deep or len(left) + len(right) > 3 else 4)
        d.image(ix, YC, 46, 152)
        hole = (len(left) - .51) * W
        d.add(f'<ellipse cx="{n(hole)}" cy="{n(YC)}" rx="27" ry="74" fill="url(#holeR)" stroke="#000" stroke-width="1.4"/>', 2)
        d.line((ix + 170, -190), (ix + 20, YC - 146), size=.6, width=2.4)
        d.text(ix + 236, -206, 'Virtual Image?', 21)
    elif a.images:
        d.image(gap0, YC, 30, 170, layer=1.7)
        d.line((gap0 + 220, -190), (gap0 + 24, YC - 92), size=.6, width=2.4)
        d.text(gap0 + 290, -206, 'Virtual Image?', 21)
    mid = (ends[0].x + ends[1].x) / 2 if not deep else (lo + hi) / 2
    py = floor_y + 190
    d.pair(mid, py, *pair)
    label = name[next(r.path for r in a.relations if r.kind == 'bipolar')]
    for s, home, edge in ((-1, ends[0], lo), (1, ends[1], hi)):
        for i in range(2):
            e = edge + s * 46 * i
            q = (mid + s * 118, py - 14 + 14 * i)
            if home.way == 'top':
                pts = [q, (e, q[1]), (e, home.y - 150 + 40 * i), (home.x - 14 * i, home.y - 150 + 40 * i), (home.x - 14 * i, home.y)]
            else:
                pts = [q, (e, q[1]), (e, home.y - 8 * i), (home.x, home.y - 8 * i)]
            up = (i == 0) == (s < 0)
            route(d, pts if up else pts[::-1], r=84, heads=(.36 if up else .64,))
        d.tag(edge + s * 23, py - 130, label)
        d.level(mid + s * 150, py + 84, '0')
    for out, up in ((96, True), (74, False)):
        pts = [(mid - 118, py + 8), (mid - 118 - out, py + 86), (mid - 118 - out * .7, py + 154), (mid, py + 206 - (0 if up else 24)), (mid + 118 + out * .7, py + 154), (mid + 118 + out, py + 86), (mid + 118, py + 8)]
        d.line(*(pts if up else pts[::-1]), heads=(.55,), color=FADE_DOWN, layer=0)
    d.level(mid, py + H / 2 + 8, '1')
    if walls:
        top = py + 296
        spots = {}
        w = 262
        for i in range(len(left) - 1):                    # through every centre on the way out
            d.line((i * W + .49 * W - 22, YC), ((i + 1) * W, YC), dash=True, color=SOFT, heads=())
        for s, k, start in ((-1, left[0], (gap0 - .51 * W - 22, YC)), (1, right[0], (ends[1].x - .49 * W + 22, YC))):
            q = (mid + s * 54, top)
            out = mid + s * 268
            down = start[0] - s * 40
            d.line(start, (down + s * 14, YC), dash=True, color=SOFT, heads=())
            route(d, [(down + s * 14, YC), (down, YC), (down, H + 56), (out, H + 56), (out, top - 34), (q[0], top - 34), q], r=54, dash=True, color=SOFT, heads=(.5, 1))
            spots[k] = q[0]
        for s, k in ((-1, pair[0]), (1, pair[1])):
            q = (mid + s * 20, top)
            route(d, [(mid + s * 118, py + 40), (mid + s * 236, py + 40), (mid + s * 236, top - 58), (q[0], top - 58), q], r=50, dash=True, color=SOFT, heads=(.45, 1))
            spots[k] = q[0]
        for i, k in enumerate(walls):
            d.floor(mid, top + i * FLOOR, k, w=w)
            for px in spots.values():
                d.line((px, top + i * FLOOR + 46), (px, top + (i + 1) * FLOOR), heads=())
        end = top + FLOOR * len(walls)
        for r in a.relations:
            if r.kind == 'projection':
                px = spots[r.path[0]]
                d.line((px, end), (px, end + 58), size=.85)
                d.text(px, end + 82, 'P', 26, r.label[1:])
        d.level(mid + 116, end + 28, 'D')


def five_more(d: Drawing, a: Analysis, members: Sequence[Centre], lead: int, walls: List[int]) -> None:
    """Five apart, inside a further centre or with one ring holding it."""
    ks = sorted(c.n for c in members)
    draw_five(d, a, (lead, 3 - lead), (ks[2], ks[3], ks[4]))
    if walls:
        x0 = 460.0
        for i, k in enumerate(walls):
            d.plate(x0 + i * W, -H / 2, k, 'r', front=i == len(walls) - 1)
        end = x0 + len(walls) * W
        starts = {ks[2]: [(-374, 0), (x0, 0)], ks[3]: [(168, -262), (214, -150), (250, -64), (x0, -64)], ks[4]: [(168, 262), (214, 150), (250, 64), (x0, 64)],
                  lead: [(8, -74), (40, -104), (100, -44), (150, -32), (x0, -32)], 3 - lead: [(8, 74), (40, 104), (100, 44), (150, 32), (x0, 32)]}
        for r in a.relations:
            if r.kind == 'projection':
                pts = starts[r.path[0]]
                y = pts[-1][1]
                d.line(*pts, heads=(), layer=.5, color='#333', width=2.8)
                d.line((x0 + .49 * W - 24, y), (end + 58, y), size=.8)
                d.text(end + 84, y, 'P', 26, r.label[1:])
        d.level(end + 40, H / 2 - 14, 'D')
        return
    held = next(c for c in members if c.inside)
    x, y, f = 150.0, 311.0, .72
    deg = 58.0
    at = 63 + 30
    px, py = x + at * math.cos(math.radians(deg)), y + at * math.sin(math.radians(deg))
    d.plate(-W / 2, -H / 2, held.inside[0].n, 'r', front=False, turn=f'translate({n(px)} {n(py)}) rotate({n(deg + 180)}) scale({f})', layer=1)
    d.number(px + 58, py - 30, held.inside[0].n)
    d.reach((px - 110, py - 110), (px + 110, py + 110))
    b = (px + 46 * math.cos(math.radians(deg)), py + 46 * math.sin(math.radians(deg)))
    d.line((px + 8, py + 13), (x + 34, y + 54), layer=2, size=.8)
    r = next(r for r in a.relations if r.kind == 'whole')
    d.line((96, 326), (-40, 232), (-384, 60), heads=(.5, 1), width=3, size=.8)
    route(d, [(-462, 20), (-560, 20), (-560, 520), (b[0] + 10, 520), b], r.label, (2, .4), r=90, heads=(.4, 1))


def two_triads(d: Drawing, a: Analysis, ks: Sequence[int]) -> None:
    """Six apart: a triad of the first three and a triad of the last three."""
    for i, three in enumerate((ks[:3], ks[3:])):
        sub = Drawing()
        t = Triad(sub, {k: Centre(k) for k in three}, {three[0]: -90.0, three[1]: 150.0, three[2]: 30.0})
        ring_levels(sub, t)
        sub.level(0, 14, 'D')
        embed(d, sub, i * 860.0, 0)


def two_stacks(d: Drawing, a: Analysis, near: Centre, far: Centre, lead: int) -> None:
    """Two walls that partly coalesce, each holding a coalesced pair."""
    name = paths(a)
    row = Row(d, [near.n], [far.n], gap=0, joined=True)
    p, q = sorted((c.n for c in near.inside), key=lambda k: k != lead)
    lo, hi = sorted(c.n for c in far.inside)                 # the one that answers p stands at the top
    top = next(r.path[-1] for r in a.relations if r.kind == 'whole' and r.path[0] == p)
    low = lo if top == hi else hi
    xl, xr = -236.0, row.end + 236.0
    d.stack(xl, YC, p, q)
    d.stack(xr, YC, top, low, right=True)
    seam = row.gap0
    d.double((row.hole(near.n) - 24, YC), (row.hole(far.n) + 24, YC))
    half_loops(d, seam, name[(far.n, near.n)], name[(near.n, far.n)], 0)
    hole = {p: (xl, YC - 57), q: (xl, YC + 57), top: (xr, YC - 57), low: (xr, YC + 57)}
    L0 = {p: (xl, YC - 117, -1), q: (xl, YC + 117, 1), top: (xr, YC - 117, -1), low: (xr, YC + 117, 1)}
    rows = {(p, top): -60.0, (top, p): -34.0, (low, p): 34.0, (q, low): 60.0}
    for r in a.relations:
        if r.kind == 'whole':
            s, e = r.path[0], r.path[-1]
            y = YC + rows[(s, e)]
            row.through(r.path, y)
            out, inn = (0.0, row.end) if s in (p, q) else (row.end, 0.0)
            sx, sy, up = L0[s]
            k = 1 if s in (p, q) else -1
            d.line((sx + k * 8, sy), (sx + k * 40, sy + up * 40), (sx + k * 100, sy + up * 34), (sx + k * 150, sy - up * 14), (out, y), heads=(.4,), color=SOFT, layer=0)
            hx, hy = hole[e]
            d.line((inn, y), (hx + k * -70, y + (hy - y) * .5), (hx - k * 24, hy + (6 if hy < YC else -6)), heads=(1,), size=.8)
            if L0[e][2] == up:
                h = YC + up * (258 + (44 if s in (top, low) else 0))
                pts = [(L0[e][0] - 7, L0[e][1]), (L0[e][0] - 7, h), (sx + 7, h), (sx + 7, sy)]
                route(d, pts, r.label, (1, .34 if s in (p, q) else .4), r=70, heads=(.62,), color=INK if s in (top, low) else SOFT)
            else:
                edge = xl - 190
                pts = [(L0[e][0] - 16, L0[e][1]), (L0[e][0] - 16, YC - 214), (edge, YC - 214), (edge, YC + 302), (sx + 12, YC + 302), (sx + 12, sy)]
                route(d, pts, r.label, (3, .6), r=70, heads=(.5,))
        elif r.kind == 'transfer':
            first, wall, e = r.path
            hx, hy = hole[e]
            k = 1 if wall == far.n else -1
            edge = row.end if k > 0 else 0.0
            sg = -1 if hy < YC else 1
            d.line((edge, YC + sg * 10), (hx - k * 92, YC + sg * 26), (hx - k * 26, hy - sg * 4), heads=(1,), color=SOFT, size=.8)
            back = 0.0 if k > 0 else row.end
            x, y0, up = L0[e]
            route(d, [(x - k * 4, y0), (x - k * 4, YC + up * (184 + (0 if k > 0 else 30))), (back - k * 34, YC + up * (184 + (0 if k > 0 else 30))), (back - k * 34, YC + up * 34), (back, YC + up * 34)],
                  r.label, (1, .2), r=40, heads=(.4,), color=SOFT, layer=1.5)
    for x in (xl, xr):
        d.level(x - 100 if x < 0 else x + 100, YC - 146, '0')
        d.level(x - 100 if x < 0 else x + 100, YC + 148, '0')
        d.level(x - 158 if x < 0 else x + 158, YC, '1')
    d.level(seam, H - 44, 'D')


def active(term: Tuple[Centre, ...], lead: int = 1) -> Drawing:
    """Chooses the layout for six centres."""
    import term_diagrams as td
    from torch_nnn.interfaces import analyse
    d, a = Drawing(), analyse(term, lead)
    around: List[int] = []
    core = term
    while len(core) == 1 and core[0].inside:
        around.append(core[0].n)
        core = core[0].inside
    walls = around[::-1]
    held = [c for c in core if c.inside]
    ks = sorted(c.n for c in core)

    def line(c: Centre) -> List[int]:
        return [k.n for k in chain_of(c)][::-1]

    def turn(c: Centre) -> int:
        return len(chain_of(c)[-1].inside)
    if len(core) == 1:
        td.draw_chain(d, [core[0].n] + walls)
    elif len(core) == 2 and not held:
        td.draw_stack_chain(d, a, ks, walls)
    elif len(core) == 2:
        x, y = sorted(core, key=lambda c: (-turn(c), -len(chain_of(c)), -max(k.n for k in walk(c))))
        deep = chain_of(x)[-1]
        inner = deep.inside
        simple = all(not c.inside for c in inner)
        if turn(x) == 0:
            draw_row(d, a, line(x), line(y), walls)
        elif turn(y) == 2:
            two_stacks(d, a, *sorted(core, key=lambda c: c.n), lead)
        elif turn(x) == 2 and simple:
            draw_stack_row(d, a, sorted(c.n for c in inner), line(x), line(y), walls)
        elif turn(x) == 3:
            triad_out(d, a, inner, line(x), line(y), walls)
        elif turn(x) == 4:
            high = sorted(c.n for c in inner)[2:]
            draw_pairs(d, a, [(3 - lead, lead), (high[0], high[1])], line(x), Answer(a, line(y)))
        else:
            p, q = sorted(inner, key=lambda c: (-turn(c), -len(chain_of(c)), -max(k.n for k in walk(c))))
            answer = Answer(a, line(y), walls)
            if turn(p):
                draw_stack_row(d, a, sorted(c.n for c in chain_of(p)[-1].inside), line(p), line(q), line(x), answer)
            else:
                draw_row(d, a, line(p), line(q), line(x), answer)
    elif len(core) == 3:
        deep = [c for c in held if turn(c) > 1]
        if deep:
            held_triad(d, a, core, walls)
        elif len(held) == 3:
            three_held(d, a, core)
        elif walls and (len(held) > 1 or any(len(chain_of(c)) > 2 for c in held)):
            triad_walls(d, a, core, walls)
        else:
            td.draw_triad(d, a, core, walls)
    elif len(core) == 4 and not held:
        draw_pairs(d, a, [(3 - lead, lead), (ks[2], ks[3])], walls)
    elif len(core) == 4:
        two = td_groups(core)
        pair = next(g for g in two if all(not c.inside for c in g))
        upper = next(g for g in two if g is not pair)
        ends = tuple(sorted(c.n for c in pair))
        over_pair(d, a, upper, (lead, 3 - lead) if ends == (1, 2) else ends, walls)
    elif len(core) == 5:
        five_more(d, a, core, lead, walls)
    else:
        two_triads(d, a, ks)
    return d


def td_groups(core):
    from torch_nnn.interfaces import groups
    return groups(core)
