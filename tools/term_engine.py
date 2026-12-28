#!/usr/bin/env python3
"""
Draws the active view of any term from one interface of one size, only ever turned.

    python3 tools/term_engine.py '(((1)2)((4)3)5)(6)(7)'      # one term, as SVG on standard output

A term is built from the inside out. What is common to every part:

    run      an interface and the chain inside it: plates one behind another, light going out
    space    what is inside a run, or the whole term: groups that face each other
    group    a pair, a triad, or two coalesced pairs in one book

Each part is laid out in its own frame, with the light going out to the right, and is turned
into place by what it is part of. So a wall is the same block whether it stands, lies or slants.
Lines that go through interfaces run in lanes. Lines that come back outside are found by search,
round everything that is in the way.
"""

import heapq
import math
import os
import sys
from typing import Dict, List, NamedTuple, Optional, Sequence, Set, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
from term_parts import INK, SOFT, H, W, Drawing, Point, bezier, catmull, n  # noqa: E402

from torch_nnn.interfaces import Analysis, Centre, Term, analyse, groups  # noqa: E402

RING, LONG = 63.0, 107.0          # half the depth and half the length of a closed surface
EYE = .49 * W                     # from the near edge of a plate to the middle of its opening
OPEN = 62.0                       # how far from the middle of an opening a line may cross it
APART = 150.0                     # between groups in one space, and round everything
Poly = List[Point]


class Frame(NamedTuple):
    x: float
    y: float
    turn: float                   # degrees, clockwise on the page

    def at(self, x: float, y: float) -> Point:
        c, s = math.cos(math.radians(self.turn)), math.sin(math.radians(self.turn))
        return self.x + c * x - s * y, self.y + s * x + c * y

    def inner(self, x: float, y: float, turn: float = 0) -> 'Frame':
        return Frame(*self.at(x, y), (self.turn + turn) % 360)

    @property
    def ahead(self) -> Point:
        return math.cos(math.radians(self.turn)), math.sin(math.radians(self.turn))


class Line:
    """One R or P: the centres it goes out through, and those it goes in through."""

    def __init__(self, label: str, kind: str, out: Tuple[int, ...], into: Tuple[int, ...]) -> None:
        self.label, self.kind, self.out, self.into = label, kind, out, into


def box(x0: float, y0: float, x1: float, y1: float) -> Poly:
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def overlap(p: Poly, q: Poly) -> bool:
    """Whether two convex shapes meet."""
    for shape in (p, q):
        for (x0, y0), (x1, y1) in zip(shape, shape[1:] + shape[:1]):
            nx, ny = y1 - y0, x0 - x1
            a = [nx * x + ny * y for x, y in p]
            b = [nx * x + ny * y for x, y in q]
            if max(a) <= min(b) or max(b) <= min(a):
                return False
    return True


def within(p: Point, shape: Poly, grow: float) -> bool:
    """Whether p is in a convex shape or nearer to it than grow."""
    x, y = p
    one = other = True                                       # on the same side of every edge, whichever way round they go
    ax, ay = shape[-1]
    for bx, by in shape:
        v = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / (math.hypot(bx - ax, by - ay) or 1)
        one, other = one and v > -grow, other and v < grow
        if not (one or other):
            return False
        ax, ay = bx, by
    return True


# --- the parts --------------------------------------------------------------------------------

class Run:
    """An interface with the chain inside it. In its frame the outer face is at 0 and light goes right."""

    def __init__(self, c: Centre, ring: bool = False) -> None:
        self.ring = ring
        self.chain = [c]                                   # outermost first
        while len(self.chain[-1].inside) == 1:
            self.chain.append(self.chain[-1].inside[0])
        self.chain.reverse()                               # innermost first
        self.ks = [k.n for k in self.chain]
        self.space: Optional[Space] = Space(self.chain[0].inside) if self.chain[0].inside else None
        self.lanes: Dict[Line, float] = {}
        self.frame = Frame(0, 0, 0)

    def near(self, j: int) -> float:
        """The near edge of the j-th interface from the inside."""
        behind = len(self.ks) - 1 - j
        if not self.ring:
            return -(behind + 1) * W
        return -2 * RING if behind == 0 else -2 * RING + 17 - behind * W

    def eye(self, j: int) -> float:
        return self.near(j) + (EYE if not self.ring or j < len(self.ks) - 1 else RING + 21)

    @property
    def back(self) -> float:
        return self.near(0)

    @property
    def funnel(self) -> float:
        return 120 + (.22 * self.space.spread if self.space else 0)

    def solid(self) -> List[Poly]:
        """The interfaces, in this frame."""
        half = LONG if self.ring else H / 2
        out = [box(self.near(len(self.ks) - 1), -half, 0, half)]
        out += [box(self.near(j), -H / 2, self.near(j) + W, H / 2) for j in range(len(self.ks) - 1)]
        if self.space:
            f = Frame(self.back - self.funnel, 0, 0)
            out += [[f.at(*p) for p in shape] for shape in self.space.solid()]
            out.append(box(self.back - self.funnel, -60, self.back, 60))
        return out

    def place(self, frame: Frame) -> None:
        self.frame = frame
        if self.space:
            self.space.place(frame.inner(self.back - self.funnel, 0))

    def runs(self) -> List['Run']:
        return [self] + (self.space.runs() if self.space else [])


class Group:
    """Centres that face each other. In the frame of the space, x is the way out and the middle is (x, y)."""

    def __init__(self, members: Sequence[Centre], kind: str, inside: bool = True, hosts: bool = False) -> None:
        self.kind = kind
        self.members = [c.n for c in members]
        self.x = self.y = 0.0
        self.outs: List[Line] = []                         # lines that leave through the wall, in order of height
        self.lanes: Dict[Line, float] = {}
        self.heights: Dict[Line, float] = {}
        self.gap = 0.0
        self.R = 168.0
        ring = kind == 'triad'
        self.run = {c.n: Run(c, ring) for c in members}
        self.angle: Dict[int, float] = {}
        if ring:
            big = sorted(members, key=lambda c: (-self.bulk(c.n), -c.n))
            left = big[0].n if self.bulk(big[0].n) > 1 else min(self.members) if hosts else max(self.members)
            rest = sorted(k for k in self.members if k != left)
            wide = 90.0 if inside and any(self.bulk(k) > 1 for k in rest) else 60.0
            self.angle = {left: 180.0, rest[0]: -wide, rest[1]: wide}
            while any(overlap(p, q) for i, a in enumerate(self.members) for b in self.members[i + 1:]
                      for p in self.local(a) for q in self.local(b)):
                self.R += 24

    def bulk(self, k: int) -> int:
        def size(c: Centre) -> int:
            return 1 + sum(map(size, c.inside))
        return size(self.run[k].chain[-1])

    @property
    def flush(self) -> bool:
        return self.kind in ('coalesced', 'joined', 'book')

    def seat(self, k: int) -> Frame:
        """The frame of a member, from the middle of the group."""
        if self.kind == 'triad':
            t = math.radians(self.angle[k])
            return Frame((self.R - RING) * math.cos(t), (self.R - RING) * math.sin(t), self.angle[k] + 180)
        i = self.members.index(k)
        if self.kind == 'book':                            # two pairs, one behind the other as seen from the wall
            return Frame(-H * (1 - i // 2), 0, 90 if i % 2 == 0 else -90)
        return Frame(0, (-1 if i == 0 else 1) * self.gap / 2, 90 if i == 0 else -90)

    def local(self, k: int) -> List[Poly]:
        f = self.seat(k)
        return [[f.at(*p) for p in shape] for shape in self.run[k].solid()]

    def solid(self) -> List[Poly]:
        return [shape for k in self.members for shape in self.local(k)]

    def bounds(self) -> Tuple[float, float, float, float]:
        pts = [p for shape in self.solid() for p in shape]
        if self.kind == 'triad':
            pts += [(min(self.R * 1.75, self.R + 250), 0), (0, -self.R * 1.5), (0, self.R * 1.5)]      # the loops outside need room
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)


def deeper(c: Centre) -> Tuple[bool, int, int]:
    def top(k: Centre) -> int:
        return max([k.n] + [top(i) for i in k.inside])

    def splits(k: Centre) -> bool:
        return len(k.inside) > 1 or any(map(splits, k.inside))
    return not splits(c), -c.height, -top(c)


class Space:
    def __init__(self, members: Sequence[Centre], inside: bool = True) -> None:
        by = groups(members)
        pairs = [g for g in by if len(g) == 2 and all(not c.inside for c in g)]
        self.groups: List[Group] = []
        if len(pairs) == 2:
            a, b = pairs
            self.groups.append(Group((a[0], a[1], b[1], b[0]), 'book'))
        for g in by:
            if len(g) == 3:
                self.groups.append(Group(g, 'triad', inside, bool(pairs)))
            elif all(not c.inside for c in g):
                if len(pairs) < 2:
                    self.groups.append(Group(g, 'coalesced'))
            else:
                joined = all(c.inside for c in g) and g[0].height == g[1].height
                g = tuple(sorted(g, key=deeper))                # the deeper side on the left, or above
                self.groups.append(Group(g, 'joined' if joined else 'facing'))
        self.exits: Dict[Line, float] = {}
        self.frame = Frame(0, 0, 0)
        # What coalesces relates from within each ring, so it stands in the middle of a triad beside it.
        self.heart = next((g for g in self.groups if g.kind in ('coalesced', 'book')), None)
        self.host = next((g for g in self.groups if g.kind == 'triad'), None) if self.heart else None
        if self.host:
            self.host.R = max(self.host.R, 430.0 if self.heart.kind == 'coalesced' else 640.0)   # its links pass at half this

    def settle(self, closed: bool) -> None:
        """Opens the gaps for the lines that turn in them, then sets the groups beside each other."""
        for g in self.groups:
            for r in g.run.values():
                if r.space:
                    r.space.settle(True)
            if g.kind == 'facing':
                g.gap = 40.0 + 20.0 * len(g.outs) if closed else 34.0
        y = 0.0
        beside = [g for g in self.groups if not (self.host and g is self.heart)]
        for g in beside:
            x0, y0, x1, y1 = g.bounds()
            g.x = -x1 if closed else -(x0 + x1) / 2
            g.y = y - y0
            y += y1 - y0 + APART
        middle = (y - APART) / 2
        if len(beside) == 1:
            middle = beside[0].y                            # a single group keeps its middle in line with the wall
        for g in beside:
            g.y -= middle
        if self.host:
            self.heart.x, self.heart.y = self.host.x + (H / 2 if self.heart.kind == 'book' else 0), self.host.y

    @property
    def spread(self) -> float:
        if len(self.groups) == 1:
            return 0.0
        return max(g.y for g in self.groups) - min(g.y for g in self.groups)

    def solid(self) -> List[Poly]:
        return [[(x + g.x, y + g.y) for x, y in shape] for g in self.groups for shape in g.solid()]

    def place(self, frame: Frame) -> None:
        self.frame = frame
        for g in self.groups:
            for k in g.members:
                s = g.seat(k)
                g.run[k].place(frame.inner(g.x + s.x, g.y + s.y, s.turn))

    def runs(self) -> List[Run]:
        return [r for g in self.groups for k in g.members for r in g.run[k].runs()]

    def every(self) -> List['Space']:
        out = [self]
        for g in self.groups:
            for r in g.run.values():
                if r.space:
                    out += r.space.every()
        return out


# --- lines back outside -----------------------------------------------------------------------

class Map:
    """A grid over the drawing for the lines that go round. They may cross one another but not run together."""
    STEP = 26.0
    EDGE = 24

    def __init__(self, solid: List[Poly], zones: List[Poly], room: float) -> None:
        xs = [x for s in solid for x, _ in s]
        ys = [y for s in solid for _, y in s]
        self.x0, self.y0 = min(xs) - room, min(ys) - room
        self.nx, self.ny = int((max(xs) + room - self.x0) / self.STEP) + 1, int((max(ys) + room - self.y0) / self.STEP) + 1
        self.shut: Set[Tuple[int, int]] = set()
        self.close: Set[Tuple[int, int]] = set()
        for shapes, grow, into in ((solid, 13.0, self.shut), (zones, 0.0, self.shut), (solid, 34.0, self.close)):
            for s in shapes:
                self.fill(s, grow, into)
        # The same as one number for each cell, with an edge round it: 1 shut, 2 off the grid.
        self.wide = self.ny + 2 * self.EDGE
        self.wall = bytearray([2]) * ((self.nx + 2 * self.EDGE) * self.wide)
        self.near = [0.0] * len(self.wall)
        self.busy = [0] * len(self.wall), [0] * len(self.wall)     # going across, going up or down
        for i in range(self.nx):
            for j in range(self.ny):
                k = (i + self.EDGE) * self.wide + j + self.EDGE
                self.wall[k] = (i, j) in self.shut
                self.near[k] = 1.2 if (i, j) in self.close else 0.0
        self.lost = 0

    def fill(self, shape: Poly, grow: float, into: Set[Tuple[int, int]]) -> None:
        cx, cy = sum(p[0] for p in shape) / len(shape), sum(p[1] for p in shape) / len(shape)
        big = []
        for x, y in shape:
            d = math.hypot(x - cx, y - cy) or 1
            big.append((x + (x - cx) / d * grow * 1.4, y + (y - cy) / d * grow * 1.4))
        a, b = self.cell((min(p[0] for p in big), min(p[1] for p in big))), self.cell((max(p[0] for p in big), max(p[1] for p in big)))
        for i in range(max(a[0], 0), min(b[0], self.nx - 1) + 1):
            for j in range(max(a[1], 0), min(b[1], self.ny - 1) + 1):
                x, y = self.x0 + i * self.STEP, self.y0 + j * self.STEP
                sides = [(q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]) for p, q in zip(big, big[1:] + big[:1])]
                if all(v >= 0 for v in sides) or all(v <= 0 for v in sides):
                    into.add((i, j))

    def cell(self, p: Point) -> Tuple[int, int]:
        return round((p[0] - self.x0) / self.STEP), round((p[1] - self.y0) / self.STEP)

    def point(self, c: Tuple[int, int]) -> Point:
        return self.x0 + c[0] * self.STEP, self.y0 + c[1] * self.STEP

    def track(self, start: Tuple[int, int], first: int, goal: Tuple[int, int], last: int) -> List[Tuple[Tuple[int, int], int]]:
        """
        The cheapest way from cell to cell, as each cell and the way it is entered. A turn costs 7, and so does
        reaching the goal from the wrong side. Going along another line costs 60 a cell and crossing one costs 3.
        A cell is one number here, and a cell with a way in is four times that and a bit.
        """
        wide, edge, wall, near, busy = self.wide, self.EDGE, self.wall, self.near, self.busy
        step = (wide, 1, -wide, -1)
        s, g = (start[0] + edge) * wide + start[1] + edge, (goal[0] + edge) * wide + goal[1] + edge
        best, came, done = [1e18] * (4 * len(wall)), {}, bytearray(4 * len(wall))
        best[4 * s + first] = 0.0
        heap = [(0.0, 4 * s + first)]
        while heap:
            here = heapq.heappop(heap)[1]
            if done[here]:
                continue
            done[here] = 1
            c, w = here >> 2, here & 3
            if c == g:
                out = [here]
                while out[-1] in came:
                    out.append(came[out[-1]])
                return [((k // 4 // wide - edge, k // 4 % wide - edge), k & 3) for k in reversed(out)]
            so_far = best[here] + 1
            for v in range(4):
                q = c + step[v]
                if v == w ^ 2 or wall[q] and (q != g or wall[q] == 2):
                    continue
                cost = (so_far if v == w else so_far + 7) + near[q] + busy[v & 1][q]
                if q == g and v != last:
                    cost += 7
                k = 4 * q + v
                if cost < best[k]:
                    best[k] = cost
                    came[k] = here
                    heapq.heappush(heap, (cost + abs(q // wide - edge - goal[0]) + abs(q % wide - edge - goal[1]), k))
        return []

    def find(self, a: Point, da: Point, b: Point, db: Point) -> List[Point]:
        """The corners of the best way from a, leaving along da, to b, arriving against db."""
        ways = ((1, 0), (0, 1), (-1, 0), (0, -1))

        def out(p: Point, d: Point) -> Tuple[int, int]:
            for t in range(1, 14):
                c = self.cell((p[0] + d[0] * (18 + t * 13), p[1] + d[1] * (18 + t * 13)))
                if c not in self.shut:
                    return c
            return c
        start, goal = out(a, da), out(b, db)
        first = max(range(4), key=lambda i: ways[i][0] * da[0] + ways[i][1] * da[1])
        last = max(range(4), key=lambda i: -ways[i][0] * db[0] - ways[i][1] * db[1])
        track = self.track(start, first, goal, last)
        if not track:
            self.lost += 1
            return [a, self.point(start), self.point(goal), b]
        for c, w in track:
            busy = self.busy[w % 2]
            k = (c[0] + self.EDGE) * self.wide + c[1] + self.EDGE
            busy[k] = 60
            self.busy[1 - w % 2][k] = max(3, self.busy[1 - w % 2][k])
        cells = [c for c, _ in track]
        turns = [cells[0]] + [q for p, q, r in zip(cells, cells[1:], cells[2:]) if (q[0] - p[0], q[1] - p[1]) != (r[0] - q[0], r[1] - q[1])] + [cells[-1]]
        pts = [self.point(c) for c in turns]
        # Straight in and out where the ends lie along the grid.
        for i, j, p, d in ((0, 1, a, da), (-1, -2, b, db)):
            if len(pts) > 2 and max(abs(d[0]), abs(d[1])) > .999:
                axis = 1 if abs(d[0]) > .5 else 0
                for e in (i, j) if abs(pts[i][axis] - pts[j][axis]) < 1 else (i,):
                    q = list(pts[e])
                    q[axis] = p[axis]
                    pts[e] = (q[0], q[1])
        pts = [a] + pts + [b]
        keep = [pts[0]]
        for p, q in zip(pts[1:], pts[2:] + [None]):         # leave out points on a straight run
            if q is None or abs((p[0] - keep[-1][0]) * (q[1] - p[1]) - (p[1] - keep[-1][1]) * (q[0] - p[0])) > 1:
                keep.append(p)
        return keep


class Near:
    """Points by the square they are in, to find those close to a place without looking at all of them."""

    def __init__(self, size: float, points: Sequence[Point]) -> None:
        self.size, self.squares = size, {}                    # type: float, Dict[Tuple[int, int], List[Point]]
        for p in points:
            self.add(p)

    def add(self, p: Point) -> None:
        self.squares.setdefault((int(p[0] // self.size), int(p[1] // self.size)), []).append(p)

    def to(self, p: Point) -> List[Point]:
        """Every point within size of p, and some a little farther."""
        i, j = int(p[0] // self.size), int(p[1] // self.size)
        return [q for a in (i - 1, i, i + 1) for b in (j - 1, j, j + 1) for q in self.squares.get((a, b), ())]


# --- the whole term ---------------------------------------------------------------------------

class Scene:
    def __init__(self, term: Term, lead: int = 1) -> None:
        self.d = Drawing()
        self.a: Analysis = analyse(term, lead)
        self.parent: Dict[int, Optional[int]] = {}

        def climb(members: Sequence[Centre], over: Optional[int]) -> None:
            for c in members:
                self.parent[c.n] = over
                climb(c.inside, c.n)
        climb(term, None)
        self.closed = len(term) == 1
        self.walls: Optional[Run] = Run(term[0]) if self.closed else None
        self.top: Optional[Space] = self.walls.space if self.walls else Space(term, False)
        if self.walls and self.top and len(self.top.groups) == 1 and self.top.groups[0].kind in ('facing', 'joined'):
            self.top.groups[0].members.reverse()             # with the wall below, the first of a pair is on the right
        self.lines = [self.split(r.label, r.kind, r.path) for r in self.a.relations if r.kind in ('whole', 'transfer', 'projection')]
        self.home: Dict[int, Run] = {}
        self.group: Dict[int, Group] = {}
        self.spaces = self.top.every() if self.top else []
        for r in ([self.walls] if self.walls else []) + (self.top.runs() if self.top else []):
            for k in r.ks:
                self.home[k] = r
        for s in self.spaces:
            for g in s.groups:
                for k in g.members:
                    self.group[k] = g
        for g in {id(g): g for g in self.group.values()}.values():
            inside = {k for m in g.members for k in g.run[m].ks} | {k for m in g.members if g.run[m].space for r in g.run[m].space.runs() for k in r.ks}
            for ln in self.lines:
                ends = [e for e in (ln.out[:1], ln.into[-1:]) if e]
                hits = [e[0] in inside for e in ends]
                if any(hits) and (len(ends) == 1 or not all(hits)):
                    g.outs.append(ln)
        if self.top:
            self.top.settle(self.closed)
        self.zones: List[Poly] = []
        self.spots: List[Point] = []
        self.tags: List[Point] = []
        self.lost = self.through_blocks = 0
        self.course: Dict[Line, List[Tuple[Point, Point]]] = {ln: [] for ln in self.lines}     # as drawn, piece by piece
        self.tracks: List[Point] = []
        self.set_down()
        self.assign()

    def split(self, label: str, kind: str, path: Tuple[int, ...]) -> Line:
        if kind == 'projection':
            return Line(label, kind, path, ())
        i = next(i for i in range(len(path) - 1) if self.parent[path[i]] == self.parent[path[i + 1]])
        return Line(label, kind, path[:i + 1], path[i + 1:])

    def set_down(self) -> None:
        """Which way the term lies: a facing pair stands across the page, with its walls below."""
        kinds = [g.kind for g in self.top.groups] if self.top else []
        if self.walls:
            down = kinds and kinds[0] in ('facing', 'joined', 'book') and len(kinds) == 1
            self.walls.place(Frame(0, 0, 90 if down else 0))
        else:
            if sorted(kinds) == ['coalesced', 'facing']:      # Campbell sets the pair below what it holds together
                pair, row = (next(g for g in self.top.groups if g.kind == k) for k in ('coalesced', 'facing'))
                row.x = row.y = pair.y = 0.0
                pair.x = -H - APART - 70
            self.top.place(Frame(0, 0, 0 if self.top.groups[-1].kind == 'triad' and len(kinds) == 1 + bool(self.top.host) else 90 if kinds == ['book'] else -90))

    # lanes ------------------------------------------------------------------------------------

    def assign(self) -> None:
        def spread(order: List[Line], arrow: bool = False) -> Dict[Line, float]:
            if arrow:                                        # half on each side of the white arrow
                low = order[:len(order) // 2]
                step = min(18.0, (OPEN - 22) / max((len(order) + 1) // 2 - 1, 1))
                return {**{ln: -22 - step * (len(low) - 1 - i) for i, ln in enumerate(low)},
                        **{ln: 22 + step * i for i, ln in enumerate(order[len(low):])}}
            step = min(26.0, 2 * OPEN / max(len(order) - 1, 1))
            return {ln: (i - (len(order) - 1) / 2) * step for i, ln in enumerate(order)}

        def do(s: Space) -> None:
            for g in s.groups:
                rank: Dict[Line, List[float]] = {}
                for k in g.members:
                    r = g.run[k]
                    if r.space:
                        do(r.space)
                        r.lanes = spread(sorted(r.space.exits, key=lambda ln: r.space.exits[ln]))
                        sign = {'triad': 1}.get(g.kind, -1 if g.members.index(k) % 2 == 0 else 1)
                        for ln, y in r.space.exits.items():
                            rank.setdefault(ln, []).append(sign * y)
                through = [ln for ln in self.lines if any(k in ln.out + ln.into for k in g.members)]
                if g.kind == 'triad':
                    for k in g.members:
                        mine = [ln for ln in through if k in ln.out + ln.into]
                        if not g.run[k].space:
                            g.run[k].lanes = spread(mine)
                    side = {k: g.angle[k] for k in g.members}
                    order = sorted(g.outs, key=lambda ln: (math.sin(math.radians(side[self.member(g, ln)])), rank.get(ln, [0])[0]))
                    g.heights = {ln: (i - (len(order) - 1) / 2) * 24 for i, ln in enumerate(order)}
                    middle = [ln for ln in order if side[self.member(g, ln)] == 180.0]
                    if middle:                               # what comes from the left goes straight through
                        off = sum(g.heights[ln] for ln in middle) / len(middle)
                        g.heights = {ln: h - off for ln, h in g.heights.items()}
                else:
                    def key(ln: Line, rank: Dict = rank, g: Group = g) -> Tuple:
                        v = rank.get(ln, [0.0])
                        return (ln in g.outs, sum(v) / len(v))
                    if g.kind == 'book':
                        for i in (0, 2):
                            pair = [ln for ln in through if any(k in ln.out + ln.into for k in g.members[i:i + 2])]
                            g.lanes.update(spread(pair, True))
                    else:
                        g.lanes = spread(sorted(through, key=key), g.flush)
                    for i, k in enumerate(g.members):
                        g.run[k].lanes = {ln: (-u if i % 2 == 0 else u) for ln, u in g.lanes.items() if ln in through and (k in ln.out + ln.into)}
                    # Lines that leave turn in the gap: the outermost lane nearest to its own wall.
                    top = sorted((ln for ln in g.outs if self.member(g, ln) == g.members[0] or g.kind == 'book' and g.members.index(self.member(g, ln)) % 2 == 0), key=lambda ln: -g.lanes[ln])
                    low = sorted((ln for ln in g.outs if ln not in top), key=lambda ln: g.lanes[ln])
                    order = top + low
                    g.heights = {ln: (i - (len(order) - 1) / 2) * 20 for i, ln in enumerate(order)}
                s.exits.update({ln: g.y + h for ln, h in g.heights.items()})
        if self.top:
            do(self.top)
        if self.walls:
            order = sorted(self.top.exits, key=lambda ln: self.top.exits[ln]) if self.top else self.lines
            self.walls.lanes = spread(order)

    def member(self, g: Group, ln: Line) -> int:
        """The member of the group this line starts or ends in."""
        for k in g.members:
            r = g.run[k]
            inside = set(r.ks) | ({x for q in r.space.runs() for x in q.ks} if r.space else set())
            if ln.out and ln.out[0] in inside or ln.into and ln.into[-1] in inside:
                return k
        raise KeyError(ln.label)

    # drawing ----------------------------------------------------------------------------------

    def draw(self) -> Drawing:
        d = self.d
        everything = ([self.walls] if self.walls else []) + (self.top.runs() if self.top else [])
        for r in everything:
            self.blocks(r)
        for s in self.spaces:
            for g in s.groups:
                self.facing(s, g)
        for r in everything:
            self.through(r)
        if self.walls:
            self.out()
        self.round(everything)
        if not self.closed and self.top:
            for g in self.top.groups:
                if g.kind == 'triad':
                    self.dark([self.top.frame.at(g.x - (0 if g is not self.top.host else g.R * .5), g.y)])
                elif not g.flush:
                    out = 24 if not self.a.images else 62
                    self.dark([self.top.frame.at(g.x - side * (H / 2 + far), g.y + up) for far in (out, out + 30, 2 * out + 60) for side in (1, -1) for up in (0, 26, -26, 52, -52)])
        self.levels(everything)
        return d

    def blocks(self, r: Run) -> None:
        d, f = self.d, r.frame
        g = self.group.get(r.ks[-1])
        for j, k in enumerate(r.ks):
            last = j == len(r.ks) - 1
            if r.ring and last:
                d.ring(*f.at(-RING, 0), k, f.turn)
                continue
            x = r.near(j)
            d.plate(0, 0, k, 'r', front=last or r.ring and j == len(r.ks) - 2, book=bool(last and g and g.flush),
                    turn=f'translate({n(f.at(x, 0)[0])} {n(f.at(x, 0)[1])}) rotate({n(f.turn)}) translate(0 {n(-H / 2)})', layer=1 + .01 * j)
            d.reach(*(f.at(*p) for p in box(x, -H / 2, x + W, H / 2)))
            low = f.ahead[0] - .01 >= 0                    # the number stays at the lower or left end of its block
            side = 1 if low else -1
            d.number(*f.at(x + .19 * W, side * .335 * H), k)

    def facing(self, s: Space, g: Group) -> None:
        d = self.d
        F = s.frame.inner(g.x, g.y)
        if g.kind == 'triad':
            self.triad(g, F)
            return
        if g.flush:
            for i in range(0, len(g.members), 2):
                x = -H * (1 - i // 2) if g.kind == 'book' else 0
                d.double(F.at(x, -(W - EYE) - 24), F.at(x, (W - EYE) + 24))
        half = g.gap / 2
        if len(g.members) == 2 and any(self.parted(g, *v.images[0]) for v in self.a.views if v.kind == 'beside'):
            at = next((i for i, k in enumerate(g.members) if k in self.a.image_at), None)
            d.image(*F.at(0, 0 if at is None else 8 if at else -8), 157, 57, turn=F.turn, layer=2.5)
            self.spots += [F.at(v, 0) for v in (-140, 140)]
        if half:
            self.zones.append([F.at(*p) for p in box(-H / 2, -half, H / 2, half)])
        if g.kind == 'joined':
            a, b = g.members
            for x, (p, q) in ((-1, (b, a)), (1, (a, b))):
                label = next((r.label for r in self.a.relations if r.kind == 'coalescence' and r.path == (p, q)), '')
                arc = [F.at(x * (H / 2 + v), u) for u, v in ((-W, -34), (-W * .8, 22), (0, 34), (W * .8, 22), (W, -34))]
                d.line(*arc, heads=(), dash=True, width=3, layer=1.4)
                d.tag(*F.at(x * (H / 2 + 34), 0), label)
                self.spots.append(F.at(x * (H / 2 + 34), 0))
                self.zones.append([F.at(*p) for p in box(min(x * H / 2, x * (H / 2 + 60)), -W - 10, max(x * H / 2, x * (H / 2 + 60)), W + 10)])
        if g.kind == 'book' and F.turn == 90:                # Campbell's words for the two sides of Term 1
            x, y = F.at(-H * 1.5, 0)
            for i, word in enumerate(('Perceptual', 'Axis')):
                d.text(x + 86, y - 128 + i * 28, word, 25, plain=True)
                self.spots += [(x + 60, y - 128 + i * 28), (x + 112, y - 128 + i * 28)]
            d.line((x + 62, y - 86), (x + 6, y - 86), size=.55, width=1.8)
            d.add(f'<path d="M{n(x)},{n(y - 140)} V{n(y + 42)}" stroke="#000" stroke-width="2" stroke-dasharray="14 5 3 5" fill="none"/>', 0)
            for sgn, word in ((-1, 'Subjective'), (1, 'Objective')):
                d.text(x + sgn * 142, y - 40, word, 27)
                self.spots += [(x + sgn * 142 + v, y - 40) for v in (-48, 0, 48)]
                d.line((x + sgn * 14, y - 40), (x + sgn * 62, y - 40), size=.7, width=2.6)
        if g.kind == 'book':
            for sgn in (-1, 1):
                for out, back in ((96.0, sgn > 0), (60.0, sgn < 0)):
                    pts = [F.at(-H / 2 + v, sgn * (W + u)) for v, u in ((-70, 0), (-52, out * .55), (0, out), (52, out * .55), (70, 0))]
                    d.line(*(pts[::-1] if back else pts), heads=(.78,), color='#555', layer=0, size=.9)
                    self.tracks += [bezier(seg, i / 8) for seg in catmull(pts) for i in range(9)]
        if g.kind == 'coalesced' and not (s.host and s.heart is g) and not [ln for ln in self.lines if any(k in ln.out + ln.into for k in g.members) and ln.kind == 'whole']:
            self.loops(F, 0)

    def parted(self, g: Group, a: int, b: int) -> bool:
        """Whether a is behind one of the two that face and b behind the other, however much each of them holds."""
        def side(k: Optional[int]) -> Optional[int]:
            while k is not None and k not in g.members:
                k = self.parent[k]
            return k
        return {side(a), side(b)} == set(g.members)

    def loops(self, F: Frame, x: float) -> None:
        """A coalesced pair by itself: the light each has goes round to the other."""
        for out, back in ((96.0, False), (74.0, True)):
            pts = [F.at(x - (H / 2) * u - out * v, w) for u, v, w in ((.1, 0, -W), (.6, .4, -W - 52), (1, .7, -W - 20), (1, 1, 0), (1, .7, W + 20), (.6, .4, W + 52), (.1, 0, W))]
            self.d.line(*(pts[::-1] if back else pts), heads=(.55,), color=SOFT if back else INK, layer=0)
            self.tracks += [bezier(seg, i / 8) for seg in catmull(pts) for i in range(9)]

    def triad(self, g: Group, F: Frame) -> None:
        """The double identity of three rings: two lines each way inside, and one each way round outside."""
        d = self.d
        where = {k: (F.turn + g.angle[k]) % 360 for k in g.members}
        cx, cy = F.x, F.y

        def polar(r: float, deg: float) -> Point:
            return cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))
        if g.R <= 300:
            self.zones.append([polar(g.R - 34, 45 * i) for i in range(8)])

        def mouth(k: int, toward: int, along: float) -> Point:
            x, y = polar(g.R - 24, where[k])
            sgn = 1 if (where[toward] - where[k]) % 360 < 180 else -1
            t = math.radians(where[k] + 90)
            return x + sgn * along * math.cos(t), y + sgn * along * math.sin(t)

        def across(a: int, b: int, off: float, along: float, **style) -> None:
            p, q = mouth(a, b, along), mouth(b, a, along)
            length = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
            nx, ny = -(q[1] - p[1]) / length, (q[0] - p[0]) / length
            if nx * (p[0] + q[0] - 2 * cx) + ny * (p[1] + q[1] - 2 * cy) < 0:
                nx, ny = -nx, -ny
            p, q = (p[0] + nx * off, p[1] + ny * off), (q[0] + nx * off, q[1] + ny * off)
            mx, my = (p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy
            k = 1 - 11 / max(math.hypot(mx, my), 11.0)
            m = (cx + mx * k, cy + my * k)
            d.line(p, m, q, **style)
            if g.R > 300:                                    # long enough for a letter to land on
                self.tracks += [(u[0] + (v[0] - u[0]) * i / 14, u[1] + (v[1] - u[1]) * i / 14) for u, v in ((p, m), (m, q)) for i in range(15)]
        extra: Dict[Tuple[int, int], int] = {}
        for i, a in enumerate(g.members):
            for b in g.members[i + 1:]:
                if (where[b] - where[a]) % 360 <= 180:
                    a_, b_ = b, a
                else:
                    a_, b_ = a, b
                at = .55 if g.R > 300 else .78                  # clear of the letters, where it has any
                across(a_, b_, 8, 32, heads=(at,), width=2.6, size=.7)
                across(b_, a_, -8, 24, heads=(at,), width=2.6, size=.7)
                da = where[b_]
                db = da + (where[a_] - da) % 360
                wide = db - da
                near = 168 / g.R                                # degrees that keep the ends on the rings
                for far, spread in ((g.R + 212 + (wide - 120) * .9, 9 * near), (g.R + 242 + (wide - 120) * .9, 17 * near)):
                    arc = (polar(g.R + 56, da + spread), polar(far, da + 25), polar(far, db - 25), polar(g.R + 56, db - spread))
                    d.curve([arc], heads=(), color='#555', width=2.6, layer=.5)
                    self.tracks += [bezier(arc, i / 24) for i in range(25)]
        if g.R > 300:
            for q in self.a.relations:
                if q.kind == 'identity' and q.path[0] in g.members:
                    a, b = q.path
                    p0, p1 = polar(g.R - 24, where[a]), polar(g.R - 24, where[b])
                    at = (p0[0] + (p1[0] - p0[0]) * .27, p0[1] + (p1[1] - p0[1]) * .27)
                    d.tag(*at, q.label)
                    self.spots.append(at)
        for ln in self.lines:
            if ln.kind == 'projection' or ln in g.outs or not (ln.out and ln.into):
                continue
            a, b = ln.out[-1], ln.into[0]
            if a in g.members and b in g.members:
                i = extra[(min(a, b), max(a, b))] = extra.get((min(a, b), max(a, b)), 0) + 1
                sgn = 1 if i % 2 else -1
                across(a, b, sgn * (24 + 15 * ((i - 1) // 2)), 40 if sgn > 0 else 14, heads=(.84,), width=3, size=.8)
                self.course[ln].append((mouth(a, b, 0), mouth(b, a, 0)))
        for (a, b) in self.a.images:
            if a in g.members and b in g.members:
                p, q = polar(g.R - 24, where[a]), polar(g.R - 24, where[b])
                mx, my = (p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy
                k = 1 + (112 if g.R > 300 else 62) / max(math.hypot(mx, my), 1)
                x, y = cx + mx * k, cy + my * k
                d.image(x, y, 56, 78, f'{min(a, b)},{max(a, b)}', math.degrees(math.atan2(my, mx)), layer=1)
                self.spots += [(x + 40 * math.cos(t), y + 40 * math.sin(t)) for t in range(6)]

    # through the interfaces ---------------------------------------------------------------------

    def through(self, r: Run) -> None:
        """What shows of each line inside a run, and how it goes on to the wall, the gap or the other side."""
        d, f = self.d, r.frame
        g = self.group.get(r.ks[-1])
        top = r.ks[-1]
        for ln, y in r.lanes.items():
            outward = top in ln.out
            path = [k for k in (ln.out if outward else ln.into[::-1]) if k in r.ks]
            js = [r.ks.index(k) for k in path]
            for j in js[:-1]:
                a, b = (r.eye(j) - 24, y), (r.near(j + 1), y)
                if r.ring and j + 1 == len(r.ks) - 1:
                    b = (r.near(j + 1) + 6, y)
                p, q = (f.at(*a), f.at(*b)) if outward else (f.at(*b), f.at(a[0] + 2, y))
                d.line(p, q, size=.8)
                self.course[ln].append((p, q))
            if not g or r.ring:
                continue
            s = next(s for s in self.spaces if g in s.groups)
            G = s.frame.inner(g.x, g.y)
            u = g.lanes[ln]
            if g.kind == 'book':
                continue
            i = g.members.index(top)
            sgn = -1 if i == 0 else 1
            depth = sgn * (g.gap / 2 + W - EYE)
            if ln in g.outs:
                h = g.heights[ln]
                if not g.flush:                               # otherwise the funnel draws all of it
                    self.corner(ln, [G.at(u, depth + sgn * 24), G.at(u, h), G.at(-g.x, h)], outward)
            elif outward:
                other = g.run[next(k for k in g.members if k != top)]
                far = -depth
                if other.ks[-1] in ln.into:
                    p, q = G.at(u, depth + sgn * 24), G.at(u, far - math.copysign(22, far))
                    d.line(p, q, size=.9)
                    self.course[ln].append((p, q))
        if r.space:
            self.funnel(r)

    def corner(self, ln: Line, pts: List[Point], outward: bool) -> None:
        a, b, c = pts
        self.course[ln] += [(a, b), (b, c)] if outward else [(c, b), (b, a)]
        r = min(20.0, math.hypot(b[0] - a[0], b[1] - a[1]) * .9, math.hypot(c[0] - b[0], c[1] - b[1]) * .9)

        def toward(p: Point, q: Point, k: float) -> Point:
            m = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
            return p[0] + (q[0] - p[0]) / m * k, p[1] + (q[1] - p[1]) / m * k
        p, q = toward(b, a, r), toward(b, c, r)
        k = .55
        bend = (p, (p[0] + (b[0] - p[0]) * k, p[1] + (b[1] - p[1]) * k), (q[0] + (b[0] - q[0]) * k, q[1] + (b[1] - q[1]) * k), q)
        curve = [(a, a, p, p), bend, (q, q, c, c)]
        if not outward:
            curve = [seg[::-1] for seg in reversed(curve)]
        self.d.curve(curve, heads=() if outward else (1,), size=.8)

    def funnel(self, r: Run) -> None:
        """From the way out of the space inside to the lanes of the wall."""
        d, f, s = self.d, r.frame, r.space
        for ln, h in s.exits.items():
            if ln not in r.lanes:
                continue
            g = next(g for g in s.groups if ln in g.heights)
            outward = r.ks[0] in ln.out
            a, b = f.at(r.back - r.funnel, h), f.at(r.back, r.lanes[ln])
            if g.kind == 'triad':
                k = self.member(g, ln)
                t = math.radians(g.angle[k])
                m = s.frame.at(g.x + (g.R - 24) * math.cos(t), g.y + (g.R - 24) * math.sin(t))
                if g.angle[k] == 180.0:
                    a = m
                else:
                    mine = [q for q in g.heights if self.member(g, q) == k]
                    step = 15 * (mine.index(ln) - (len(mine) - 1) / 2) * (1 if g.angle[k] < 0 else -1)
                    m = s.frame.at(g.x + (g.R - 24) * math.cos(t) + step, g.y + (g.R - 24) * math.sin(t))
                    bend = s.frame.at(g.x + (g.R - 24) * math.cos(t) - (34 if abs(g.angle[k]) < 90 else 0) + step, h)
                    self.corner(ln, [m, bend, a], outward)
            if g.kind == 'book':
                continue
            c1, c2 = f.at(r.back - r.funnel * .5, h), f.at(r.back - r.funnel * .5, r.lanes[ln])
            if g.flush:                                       # no gap to turn in: from the opening over the edge
                k = g.members.index(self.member(g, ln))
                y = (-1 if k == 0 else 1) * (g.gap / 2 + W - EYE)
                a, c1 = s.frame.at(g.x + max(g.lanes[ln], 26), g.y + y), s.frame.at(g.x + H / 2 + 40, g.y + y * .9)
            curve = [(a, c1, c2, b)]
            if not outward:
                curve = [(b, c2, c1, a)]
            d.curve(curve, heads=(1,) if outward or g.flush else (), size=.8)
            self.course[ln].append((curve[0][0], curve[0][3]))
        if all(g.kind != 'book' for g in s.groups):
            wide = r.funnel * (.55 if len(s.groups) > 1 else 1)   # with several groups the lines come in from above and below
            self.zones.append([f.at(*p) for p in box(r.back - wide, -OPEN - 20, r.back, OPEN + 20)])

    def out(self) -> None:
        """What leaves the last wall goes to D."""
        r, d = self.walls, self.d
        last = len(r.ks) - 1
        down = r.frame.turn == 90
        gone = sorted([ln for ln in self.lines if ln.kind == 'projection'] or [None], key=lambda ln: r.lanes.get(ln, 0))
        near = min((r.lanes[b] - r.lanes[a] for a, b in zip(gone, gone[1:])), default=99)
        fan = 1 if down else max(1, 33 / near)                # they spread once they are out, so that each letter has its own height
        for i, ln in enumerate(gone):
            y = r.lanes.get(ln, 0)
            far = 64 + (40 * (i % (2 if near >= 18 else 3)) if down else 0)     # letters side by side need rows
            if ln is None:                                    # Universal Hierarchy: one line, and he gives it no letter
                for j in range(last):
                    d.line(r.frame.at(r.eye(j) - 24, 0), r.frame.at(r.near(j + 1), 0), size=.8)
                d.line(r.frame.at(r.back - 78, 0), r.frame.at(r.back + 4, 0), heads=())
            d.line(r.frame.at(r.eye(last) - 24, y), r.frame.at(0, y), r.frame.at(far, y * fan), size=.9)
            if ln:
                self.course[ln].append((r.frame.at(r.eye(last) - 24, y), r.frame.at(far, y)))
                d.text(*r.frame.at(far + 28, y * fan), 'P', 27, ln.label[1:])
        self.dark([r.frame.at(34, side * (H * .33 if down else H / 2 - 20 if fan == 1 else H / 2 + 14)) for side in (1, -1)])

    def dark(self, places: List[Point]) -> None:
        """D, where the light has gone out to. The first of these places with nothing on it, or the clearest."""
        def clear(p: Point, enough: float = 56.0) -> float:
            line = min((math.dist(p, q) for q in self.tracks), default=99.0)
            word = min((math.dist(p, q) for q in self.spots), default=99.0)
            return min(line, 26.0) + min(word, enough)
        best = max(places, key=lambda p: (round(clear(p)), -places.index(p)))
        if min((math.dist(best, q) for q in self.spots), default=99.0) < 57:       # it would touch a label: farther off, if it can
            x, y = best
            best = max((best, *places, *((x + a, y + b) for a in (0, -46, 46) for b in (0, -46, 46))), key=lambda p: round(clear(p, 70.0)))
        self.spots.append(best)
        self.d.level(*best, 'D')

    # outside --------------------------------------------------------------------------------------

    def leaf(self, k: int, ln: Line) -> Tuple[Point, Point]:
        """Where a line meets the L0 behind an innermost centre, and which way is out from there."""
        r = self.home[k]
        c, s = r.frame.ahead
        return r.frame.at(r.back, r.lanes.get(ln, 0.0)), (-c, -s)

    def round(self, runs: List[Run]) -> None:
        solid = [[r.frame.at(*p) for p in shape] for r in runs for j in range(len(r.ks))
                 for shape in [box(r.near(j), -(LONG if r.ring and j == len(r.ks) - 1 else H / 2), r.near(j) + (2 * RING if r.ring and j == len(r.ks) - 1 else W), LONG if r.ring and j == len(r.ks) - 1 else H / 2)]]
        if self.walls:
            solid.append([self.walls.frame.at(*p) for p in box(0, -H / 2, 130, H / 2)])
        back = [ln for ln in self.lines if ln.kind != 'projection']
        dashed: List[Tuple[Point, Point, Point, Point, bool]] = []
        for r in runs:
            if r.space:
                for g in r.space.groups:
                    if g.kind == 'book':
                        c, s = r.frame.ahead
                        for ln in g.outs:
                            wall = r.frame.at(r.back, r.lanes[ln])
                            if ln.out and ln.out[0] in g.members:
                                a, da = self.leaf(ln.out[0], ln)
                                dashed.append((a, da, wall, (-c, -s), False))
                                self.course[ln].append((a, wall))
                            elif ln.into and ln.into[-1] in g.members:      # an answer that completes in one of the four
                                b, db = self.leaf(ln.into[-1], ln)
                                dashed.append((wall, (-c, -s), b, db, False))
                                self.course[ln].append((wall, b))
        for sp in self.spaces:
            if sp.host:
                heart = sp.heart.members
                for k in sp.host.members:
                    b, db = self.behind(sp.host.run[k].ks[0], -20)
                    near = min(heart, key=lambda q: math.dist(self.behind(q, 34)[0], b))
                    a, da = self.behind(near, 34 if dashed and dashed[-1][0] == self.behind(near, -34)[0] else -34)
                    dashed.append((a, da, b, db, True))
        self.solid = solid
        grid = Map(solid, self.zones, 150 + 34 * len(back))
        spots = self.spots

        def far(ln: Line) -> float:
            a, b = self.leaf(ln.into[-1], ln)[0], self.start(ln)[0]
            return math.hypot(a[0] - b[0], a[1] - b[1])
        for a, da, b, db, both in dashed:
            self.lay(grid.find(a, da, b, db), '', SOFT, spots, dash=True, both=both)
        for r in self.a.relations:
            if r.kind == 'bipolar':                          # round through the pair that holds the other two together
                ends, pair = (r.path[0], r.path[-3]), r.path[-2:]
                for k in ends:
                    a, da = self.behind(k, 0)
                    m = min(pair, key=lambda q: math.dist(self.behind(q, 0)[0], a))
                    self.lay(grid.find(a, da, *self.behind(m, 0)), r.label, INK, spots, both=True)
        for i, ln in enumerate(sorted(back, key=far)):
            (a, da), (b, db) = self.leaf(ln.into[-1], ln), self.start(ln)
            pts = grid.find(a, da, b, db)
            self.lay(pts, ln.label, INK if i % 2 == 0 else SOFT, spots)

        self.lost = grid.lost

    def behind(self, k: int, off: float) -> Tuple[Point, Point]:
        """A point on the L0 side of the run that begins with k, and the way out from there."""
        r = self.home[k]
        c, s = r.frame.ahead
        return r.frame.at(r.back, off), (-c, -s)

    def start(self, ln: Line) -> Tuple[Point, Point]:
        if ln.kind != 'transfer':
            return self.leaf(ln.out[0], ln)
        r = self.home[ln.out[0]]                             # it starts between a wall and what the wall holds
        x = r.near(len(r.ks) - 1)
        g = self.group[ln.out[0]]
        side = 1 if g.lanes[ln] * (-1 if g.members.index(ln.out[0]) == 0 else 1) >= 0 else -1
        a, b = r.frame.at(x + 6, side * H / 2), r.frame.at(x + 6, side * (H / 2 + 10))
        return a, ((b[0] - a[0]) / 10, (b[1] - a[1]) / 10)

    def lay(self, pts: List[Point], label: str, color: str, spots: List[Point], dash: bool = False, both: bool = False) -> None:
        """Straight runs with round corners, with the label on the longest clear stretch."""
        curve = []
        here = pts[0]
        for i in range(1, len(pts)):
            a, b = pts[i - 1], pts[i]
            length = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
            cut = 0.0
            if i < len(pts) - 1:
                c = pts[i + 1]
                m = math.hypot(c[0] - b[0], c[1] - b[1]) or 1.0
                cut = min(58.0, length * .5, m * .5)
            stop = (b[0] - (b[0] - a[0]) / length * cut, b[1] - (b[1] - a[1]) / length * cut)
            curve.append((here, here, stop, stop))
            here = stop
            if cut:
                go = (b[0] + (c[0] - b[0]) / m * cut, b[1] + (c[1] - b[1]) / m * cut)
                k = .55
                curve.append((here, (here[0] + (b[0] - here[0]) * k, here[1] + (b[1] - here[1]) * k), (go[0] + (b[0] - go[0]) * k, go[1] + (b[1] - go[1]) * k), go))
                here = go
        runs = [(p, q) for p, q in zip(pts, pts[1:])]
        total = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in runs)
        best, tag = -1e9, pts[0]
        done = 0.0
        head = .5
        for p, q in runs:
            length = math.hypot(q[0] - p[0], q[1] - p[1])
            for t in (.5, .3, .7):
                at = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                clear = min((math.hypot(at[0] - s[0], at[1] - s[1]) for s in spots), default=400)
                score = min(length, 400) * .5 + min(clear, 200) * 1.6 - abs(t - .5) * 40
                score -= 260 if clear < 72 else 0
                score -= 300 if any(within(at, shape, 40) for shape in self.solid) else 0
                if length > 90 and score > best:
                    best, tag = score, at
                    head = (done + length * t + (62 if t < .6 else -40)) / total
            done += length
        if label:
            spots.append(tag)
        for p, q in runs:
            m = max(int(math.hypot(q[0] - p[0], q[1] - p[1]) / 14), 1)
            self.tracks += [(p[0] + (q[0] - p[0]) * i / m, p[1] + (q[1] - p[1]) * i / m) for i in range(m + 1)]
        if dash or both:
            self.d.curve(curve, color=color, dash=dash, heads=(1,), layer=0, size=.8)
            if both:
                self.d.curve([seg[::-1] for seg in reversed(curve)], color=color, dash=dash, heads=(1,), layer=0, size=.8, width=.01)
        else:
            self.d.curve(curve, color=color, heads=(min(max(head, .08), .97),), layer=0)
        self.through_blocks += any(within(p, shape, -12) for p in self.tracks[-sum(max(int(math.dist(p, q) / 14), 1) + 1 for p, q in runs):] for shape in self.solid)
        if label:
            self.d.tag(*tag, label)
            self.tags.append(tag)

    def levels(self, runs: List[Run]) -> None:
        lines, words = Near(36, self.tracks), Near(62, self.spots)

        def put(p: Point, sub: str) -> None:
            self.spots.append(p)
            words.add(p)
            self.d.level(*p, sub)

        def clear(p: Point) -> float:
            by = lines.to(p)
            near = min((math.dist(p, q) for q in by), default=99.0)
            word = min((math.dist(p, q) for q in words.to(p)), default=99.0)
            crossed = any(abs(p[0] - q[0]) < 26 and abs(p[1] - q[1]) < 14 for q in by)
            return min(near, 34) + min(word, 60) * .6 - (30 if word < 48 else 0) - (30 if crossed else 0)
        for r in runs:
            if r.space:
                continue
            half = H / 2 if not r.ring or len(r.ks) > 1 else LONG
            places = [r.frame.at(r.back - out, side * (half - up)) for out in (36, 52, 70, 92) for side in (1, -1) for up in (22, -4, -26, 52, 84, 112)]
            places += [r.frame.at(r.back - out, side * (half + up)) for out in (20, 0, -24, 116, 140, 166, 192, 218, -50) for side in (1, -1) for up in (28, 48, 4, -22, 72, 96, -48)]
            places = [p for p in places if not any(within(p, shape, 20) for shape in self.solid)] or places

            best = max(places, key=lambda p: round(clear(p)))     # the first of the best
            if clear(best) < 40:                              # nothing free close by: look round about, nearest first
                x, y = r.frame.at(r.back, 0)
                about = [(x + far * math.cos(t / 4), y + far * math.sin(t / 4)) for far in range(60, 330, 14) for t in range(25)]
                free = [p for p in about if not any(within(p, shape, 20) for shape in self.solid)]
                best = max([best, *free], key=lambda p: min(round(clear(p)), 52))      # the first of the best, so the nearest
            put(best, '0')
        # The levels between one interface and the next, L1, L2 and so on, wherever there is room for them.
        for r in runs:
            for j in range(0 if r.space else 1, len(r.ks)):
                deep = max(c.height for c in r.chain[j].inside)
                if r.ring and j == len(r.ks) - 1 and not r.space:
                    places = [r.frame.at(-2 * RING - 8, side * (H / 2 + 24)) for side in (1, -1)]
                else:
                    places = [r.frame.at(r.near(j) - out, side * (H / 2 + up)) for side in (1, -1) for out, up in ((30, 22), (12, 26), (40, 6))]
                for p in places:
                    if (all(abs(p[0] - q[0]) > 24 or abs(p[1] - q[1]) > 24 for q in lines.to(p)) and all(math.dist(p, q) > 60 for q in words.to(p))
                            and not any(within(p, shape, 17) for shape in self.solid + self.zones)):
                        put(p, str(deep))
                        break


def active(term: Term, lead: int = 1) -> Drawing:
    return Scene(term, lead).draw()
