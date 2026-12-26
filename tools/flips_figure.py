#!/usr/bin/env python3
"""
Draws docs/figures/flip.svg and flip-groups.svg from torch_nnn/flips.py.

    python3 tools/flips_figure.py
"""

from collections import defaultdict
from math import cos, pi, sin
from typing import Dict, List, Tuple

from apl_figure import KIND, Placed, bound, pack, place
from ngram_figures import GREY, INK, Drawing

from torch_nnn.algebra import kind
from torch_nnn.apl import CODES
from torch_nnn.flips import groups, turn
from torch_nnn.interfaces import parse
from torch_nnn.matula import nth_prime, prime_factorization, prime_index
from torch_nnn.system5_terms import SYSTEM_4

Near = Dict[int, List[int]]
Box = Tuple[float, float, float, float]
ACROSS, PANEL, HIGH, LEFT = 6, 192, 176, 24


# --- two flips in a row -----------------------------------------------------------------------

def circles(d: Drawing, c: Placed, x: float, y: float, scale: float, turning: int) -> None:
    x, y = x + c.x * scale, y + c.y * scale
    mark = c.centre.n == turning
    colour, width = (KIND['bridge'], 3.6) if mark else ('#7a7a7a', 1.6)
    d.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{c.r * scale:.1f}" fill="{colour}" fill-opacity="0.08" '
                   f'stroke="{colour}" stroke-width="{width}"/>')
    d.text(x, y + ((13 - c.r) * scale if c.inside else 6), c.centre.n, 17, KIND['bridge'] if mark else INK, 600)
    for inner in c.inside:
        circles(d, inner, x, y, scale, turning)


def one_flip() -> None:
    d = Drawing(420)
    d.text(40, 44, 'Turning a circle inside out', 24, INK, 600, 'start')
    d.text(40, 72, 'What the marked circle holds comes out, and everything outside it goes in. These are two steps of Campbell’s '
                   'System 4.', 15, anchor='start')
    now = parse(SYSTEM_4[4])
    for i, (name, centre, sums) in enumerate((('Term 4', 3, '14 = 7 · 2'), ('Term 2', 2, '12 = 2 · 6'), ('Term 8', 0, '13 = 1 · 13'))):
        x = 200 + i * 400
        packed = pack([place(c) for c in now])
        bx, by, _ = bound(packed)
        for c in packed:
            circles(d, c, x - bx * 1.9, 220 - by * 1.9, 1.9, centre)
        d.text(x, 362, name, 18, INK, 600)
        d.text(x, 386, sums, 15)
        if centre:
            d.line((x + 150, 220), (x + 244, 220), GREY, 2)
            d.shape([(x + 256, 220), (x + 242, 213), (x + 242, 227)], GREY, 1, GREY)
            d.text(x + 200, 204, f'turn {centre}', 15, INK, 600)
            d.text(x + 200, 246, '7 · 2 → 4 · 3' if i == 0 else '2 · 6 → 1 · 13', 14)
            now = turn(now, centre)
    d.save('flip.svg')


# --- the groups as free trees -----------------------------------------------------------------

def tree(m: int) -> Near:
    """The free tree behind a term, node 0 being the outside."""
    near: Near = defaultdict(list)

    def grow(m: int, at: int) -> None:
        for p, times in prime_factorization(m) if m > 1 else []:
            for _ in range(times):
                new = len(near)
                near[new].append(at)
                near[at].append(new)
                grow(prime_index(p), new)
    near[0] = []
    grow(m, 0)
    return near


def seen_from(near: Near, at: int, back: int = -1) -> int:
    """The Matula number of the tree with its root at a node."""
    m = 1
    for v in near[at]:
        if v != back:
            m *= nth_prime(seen_from(near, v, at))
    return m


def reach(near: Near, at: int, back: int = -1) -> int:
    return max((1 + reach(near, v, at) for v in near[at] if v != back), default=0)


def leaves(near: Near, at: int, back: int) -> int:
    return sum(leaves(near, v, at) for v in near[at] if v != back) or 1


def layout(near: Near) -> Dict[int, Tuple[float, float]]:
    """Spread out from the middle, or from the two middles, each branch taking room for its leaves."""
    least = min(reach(near, v) for v in near)
    middle = [v for v in near if reach(near, v) == least]
    spots: Dict[int, Tuple[float, float]] = {}

    def spread(at: int, back: int, x: float, y: float, start: float, room: float) -> None:
        spots[at] = (x, y)
        onward = sorted((v for v in near[at] if v != back), key=lambda v: (-reach(near, v, at), -leaves(near, v, at)))
        if len(onward) > 2:       # the longest branches opposite one another
            onward = [onward[0], *onward[2:2 + (len(onward) - 2 + 1) // 2], onward[1], *onward[2 + (len(onward) - 2 + 1) // 2:]]
        total = sum(leaves(near, v, at) for v in onward)
        turned = start
        for v in onward:
            wide = room * leaves(near, v, at) / total
            angle = turned + wide / 2
            spread(v, at, x + cos(angle), y + sin(angle), angle - min(wide, 2.9) / 2, min(wide, 2.9))
            turned += wide
    if len(middle) == 1:
        first = max(near[middle[0]], key=lambda v: (reach(near, v, middle[0]), leaves(near, v, middle[0])), default=None)
        room = 2 * pi
        share = leaves(near, first, middle[0]) / sum(leaves(near, v, middle[0]) for v in near[middle[0]]) if first is not None else 1
        spread(middle[0], -1, 0, 0, pi - room * share / 2, room)
    else:
        a, b = middle
        spread(a, b, -0.5, 0, pi - 1.45, 2.9)
        spread(b, a, 0.5, 0, -1.45, 2.9)
    return spots


def clearest(v: int, wide: float, middle: float, near: Near, at: Dict[int, Tuple[float, float]], taken: List[Box]) -> Box:
    """Where to put a label beside node v so that it covers as little as possible."""
    x, y = at[v]
    places = [(x - wide / 2, y + 10), (x - wide / 2, y - 20), (x + 11, y - 5), (x - 11 - wide, y - 5),
              (x + 6, y + 8), (x + 6, y - 18), (x - 6 - wide, y + 8), (x - 6 - wide, y - 18), (x + 13, y + 4), (x + 13, y - 14)]

    def covers(k: int) -> Tuple[float, int]:
        left, top = places[k]
        right, bottom = left + wide, top + 10
        over = 10 * (abs(left + wide / 2 - middle) + wide / 2 > PANEL / 2 - 1)
        over += 10 * sum(left < b[2] + 3 and b[0] < right + 3 and top < b[3] + 1 and b[1] < bottom + 1 for b in taken)
        over += 10 * sum(left - 9 < a < right + 9 and top - 8 < b < bottom + 8 for w, (a, b) in at.items() if w != v)
        for a in near:
            for b in near[a]:
                if a < b:
                    line = [(at[a][0] + (at[b][0] - at[a][0]) * t / 20, at[a][1] + (at[b][1] - at[a][1]) * t / 20) for t in range(21)]
                    over += any(left - 1 < px < right + 1 and top - 1 < py < bottom + 1 for px, py in line) * 3
        return over, k
    left, top = places[min(range(len(places)), key=covers)]
    return left, top, left + wide, top + 10


def group_panel(d: Drawing, m: int, x: float, y: float, prefix: str) -> None:
    near = tree(m)
    spots = layout(near)
    xs, ys = [p[0] for p in spots.values()], [p[1] for p in spots.values()]
    step = min(52, (PANEL - 40) / max(max(xs) - min(xs), 0.1), (HIGH - 56) / max(max(ys) - min(ys), 0.1))
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    at = {v: (x + (px - mx) * step, y + (py - my) * step) for v, (px, py) in spots.items()}
    for v in near:
        for w in near[v]:
            if v < w:
                d.line(at[v], at[w], '#a9a9a9', 1.6)
    taken: List[Box] = []
    for v in sorted(near, key=lambda v: -len(near[v])):
        number = seen_from(near, v)
        d.dot(at[v], 7.5, KIND[kind(number)])
        code, name = CODES[number]
        d.parts[-1] = d.parts[-1].replace('/>', f'><title>{code} {name}</title></circle>')
        label = code[len(prefix):]
        box = clearest(v, 6.3 * len(label), x, near, at, taken)
        taken.append(box)
        d.text((box[0] + box[2]) / 2, box[3] - 1, label, 11, INK, 500)
        d.parts[-1] = d.parts[-1].replace('<text ', '<text paint-order="stroke" stroke="#fff" stroke-width="4" ')


def all_groups() -> None:
    rows = [(4, 'System 4: 9 terms in 3 groups', 'T'), (5, 'System 5: 20 terms in 6 groups', '5T'),
            (6, 'System 6: 48 terms in 11 groups', '6T')]
    height = 150 + sum(52 + HIGH * -(-len(groups(n)) // ACROSS) for n, _, _ in rows)
    d = Drawing(height)
    d.text(40, 44, 'Every group of terms is one tree, seen from each of its points', 24, INK, 600, 'start')
    d.text(40, 72, 'A point is a region of the drawing and a line is a circle. The label is the term you get by standing there. '
                   'Crossing a line is a flip.', 15, anchor='start')
    x = 40
    for k, words in (('closed', 'closed: at the end of a branch'), ('open', 'open: next to an end'), ('bridge', 'bridge: next to no end')):
        d.dot((x + 8, 101), 7.5, KIND[k])
        d.text(x + 24, 106, words, 14, INK, anchor='start')
        x += 60 + 7.1 * len(words)
    y = 130
    for n, heading, prefix in rows:
        d.text(40, y + 34, heading, 17, INK, 600, 'start')
        found = sorted(groups(n), key=len)
        for i, g in enumerate(found):
            group_panel(d, g[0], LEFT + (i % ACROSS + 0.5) * PANEL, y + 52 + (i // ACROSS + 0.5) * HIGH, prefix)
        y += 52 + HIGH * -(-len(found) // ACROSS)
    d.save('flip-groups.svg')


if __name__ == '__main__':
    one_flip()
    all_groups()
