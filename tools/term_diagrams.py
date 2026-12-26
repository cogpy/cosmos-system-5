#!/usr/bin/env python3
"""
Draws any System 2 to 6 term in Campbell's style, from its nesting alone.

    python3 tools/term_diagrams.py                     # all of Systems 5 and 6, into docs/figures/
    python3 tools/term_diagrams.py '((5)4)(1)(2)(3)'   # one term, as SVG on standard output

The passive view is the nested circles. The active view is laid out by what faces what:

    chain      plates one behind another, light passing through
    row        two chains of plates facing each other, with R loops above and below
    pair       two plates joined at the edge, a white double arrow between them
    triad      three rings, the only closed surfaces, linked in pairs by double lines
    around     a centre holding all of the above is a plate they project through to D

torch_nnn/interfaces.py says which relations there are. This file only places them.
What only System 6 needs is in term_diagrams6.py.
Sizes and shading are measured from Figures 29 to 41 of Fisherman's Guide and from
Campbell's System 5 drawings.
"""

import math
import os
import sys
from typing import TYPE_CHECKING, Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from torch_nnn.interfaces import Analysis, Centre, Term, analyse, centres, parse, write  # noqa: E402

if TYPE_CHECKING:
    from term_diagrams6 import Answer

Point = Tuple[float, float]

# --- the look -------------------------------------------------------------------

W, H, TAPER = 130.0, 260.0, 31.0          # a plate: width, height at the near edge, how much the far edge loses
GAP = 22.0                                # between plates that face each other
INK, SOFT = '#000', '#777'                # flow lines: near ones black, far ones grey
FONT = "font-family=\"Arial, Helvetica, 'Liberation Sans', sans-serif\" font-weight=\"bold\""

DEFS = '''<defs>
<linearGradient id="behind"><stop offset="0" stop-color="#858585"/><stop offset="1" stop-color="#f4f4f4"/></linearGradient>
<linearGradient id="front"><stop offset="0" stop-color="#858585"/><stop offset=".55" stop-color="#fbfbfb"/><stop offset="1" stop-color="#8f8f8f"/></linearGradient>
<linearGradient id="behindL" gradientTransform="rotate(180 .5 .5)"><stop offset="0" stop-color="#858585"/><stop offset="1" stop-color="#f4f4f4"/></linearGradient>
<linearGradient id="frontL" gradientTransform="rotate(180 .5 .5)"><stop offset="0" stop-color="#858585"/><stop offset=".55" stop-color="#fbfbfb"/><stop offset="1" stop-color="#8f8f8f"/></linearGradient>
<linearGradient id="down" x2="0" y2="1"><stop offset="0" stop-color="#858585"/><stop offset=".6" stop-color="#fbfbfb"/><stop offset="1" stop-color="#a5a5a5"/></linearGradient>
<linearGradient id="up" x2="0" y2="1"><stop offset="0" stop-color="#a5a5a5"/><stop offset=".4" stop-color="#fbfbfb"/><stop offset="1" stop-color="#858585"/></linearGradient>
<linearGradient id="joinL"><stop offset="0" stop-color="#8a8a8a"/><stop offset=".6" stop-color="#fbfbfb"/><stop offset="1" stop-color="#8a8a8a"/></linearGradient>
<linearGradient id="joinT" x2="0" y2="1"><stop offset="0" stop-color="#8a8a8a"/><stop offset=".6" stop-color="#fbfbfb"/><stop offset="1" stop-color="#8a8a8a"/></linearGradient>
<linearGradient id="fadeU" x2="0" y2="1"><stop offset="0" stop-color="#8c8c8c"/><stop offset=".6" stop-color="#000"/></linearGradient>
<linearGradient id="fadeV" x2="0" y2="1"><stop offset=".4" stop-color="#000"/><stop offset="1" stop-color="#8c8c8c"/></linearGradient>
<radialGradient id="away" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="350"><stop offset=".68" stop-color="#000"/><stop offset=".95" stop-color="#8c8c8c"/></radialGradient>
<linearGradient id="awayX" gradientUnits="userSpaceOnUse" x1="-260" x2="260"><stop offset="0" stop-color="#8c8c8c"/><stop offset=".25" stop-color="#000"/><stop offset=".75" stop-color="#000"/><stop offset="1" stop-color="#8c8c8c"/></linearGradient>
<linearGradient id="awayL" gradientUnits="userSpaceOnUse" x1="-400" x2="-200"><stop offset="0" stop-color="#8c8c8c"/><stop offset=".6" stop-color="#000"/></linearGradient>
<radialGradient id="holeR" gradientTransform="scale(2.1 1)" cx=".03" cy=".5" r=".56"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#484848"/></radialGradient>
<radialGradient id="holeL" gradientTransform="translate(-1.1 0) scale(2.1 1)" cx=".97" cy=".5" r=".56"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#484848"/></radialGradient>
<radialGradient id="holeD" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#484848"/></radialGradient>
<radialGradient id="ring" cx=".38" cy=".45" r=".7"><stop offset="0" stop-color="#ededed"/><stop offset=".45" stop-color="#cfcfcf"/><stop offset="1" stop-color="#858585"/></radialGradient>
<linearGradient id="rim"><stop offset="0" stop-color="#cfcfcf" stop-opacity="0"/><stop offset=".62" stop-color="#e8e8e8"/><stop offset=".9" stop-color="#fff"/></linearGradient>
<clipPath id="egg"><ellipse rx="63" ry="107"/></clipPath>
<radialGradient id="image"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#858585"/></radialGradient>
<linearGradient id="imageV" x2="0" y2="1"><stop offset="0" stop-color="#5a5a5a"/><stop offset=".33" stop-color="#fff"/><stop offset=".67" stop-color="#fff"/><stop offset="1" stop-color="#5a5a5a"/></linearGradient>
</defs>'''


def n(v: float) -> str:
    return f'{v:.1f}'.rstrip('0').rstrip('.')


class Drawing:
    """Layers of SVG that keep track of how far they reach."""

    def __init__(self) -> None:
        self.layers: Dict[float, List[str]] = {}
        self.box = [1e9, 1e9, -1e9, -1e9]

    def reach(self, *points: Point) -> None:
        for x, y in points:
            self.box = [min(self.box[0], x), min(self.box[1], y), max(self.box[2], x), max(self.box[3], y)]

    def add(self, svg: str, layer: float = 2) -> None:
        self.layers.setdefault(layer, []).append(svg)

    def body(self) -> str:
        return '\n'.join(s for k in sorted(self.layers) for s in self.layers[k])

    # words ---------------------------------------------------------------------

    def text(self, x: float, y: float, s: str, size: float = 30, sub: str = '', layer: float = 6, plain: bool = False) -> None:
        low, prime = sub.rstrip('\u2032'), '\u2032' in sub
        tail = f'<tspan dy="{n(size * .28)}" font-size="{n(size * .62)}">{low}</tspan>' if low else ''
        tail += f'<tspan dx="1" dy="{n(-size * .34)}" font-size="{n(size * .62)}">\u2032</tspan>' if prime else ''
        self.add(f'<text x="{n(x)}" y="{n(y + size * .35)}" text-anchor="middle" font-size="{n(size)}" {FONT.replace('bold', 'normal') if plain else FONT}>{s}{tail}</text>', layer)
        half = max(size * .8, len(s) * size * .29)
        self.reach((x - half, y - size * .6), (x + half, y + size * .6))

    def level(self, x: float, y: float, sub: str) -> None:
        if sub == 'D':
            self.text(x, y, 'D', 38)
        else:
            self.text(x, y, 'L', 36, sub)

    def number(self, x: float, y: float, k: int) -> None:
        self.add(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="19.5" ry="27" fill="#fff" stroke="#000" stroke-width="1.6"/>'
                 f'<text x="{n(x)}" y="{n(y + 12.5)}" text-anchor="middle" font-size="35" {FONT}>{k}</text>', 5)
        self.reach((x - 18, y - 25), (x + 18, y + 25))

    def tag(self, x: float, y: float, label: str) -> None:
        """R1 and its like, in a white oval."""
        sub = label[1:]
        rx, ry, size = (31, 37, 34) if len(sub) < 3 else (36, 23, 27)
        self.add(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{rx}" ry="{ry}" fill="#fff" stroke="#000" stroke-width="1.4"/>', 6)
        self.reach((x - rx, y - ry), (x + rx, y + ry))
        self.text(x, y - 1, label[0], size, sub, 7)

    # surfaces ------------------------------------------------------------------

    def plate(self, x: float, y: float, k: int, face: str, front: bool = True, turn: str = '', layer: float = 1, book: bool = False) -> None:
        """A flat interface. face 'r' sends light right, 'l' left. front: nothing overlaps its far edge."""
        far = [(x + W, y + TAPER), (x + W, y + H - TAPER)]
        pts = [(x, y), *far, (x, y + H)]
        hx = x + .49 * W
        nx = x + .18 * W
        if face == 'l':
            pts = [(2 * x + W - px, py) for px, py in pts]
            hx, nx = 2 * x + W - hx, 2 * x + W - nx
        fill = ('front' if front else 'behind') + ('L' if face == 'l' else '')
        shape = f'<polygon points="{" ".join(f"{n(a)},{n(b)}" for a, b in pts)}"'
        if book:
            o, i = (x, x + W) if face == 'r' else (x + W, x)
            c = o + (i - o) * .6
            shape = (f'<path d="M{n(o)},{n(y)} Q{n(c)},{n(y + 5)} {n(i)},{n(y + 42)} V{n(y + H - 42)} Q{n(c)},{n(y + H - 5)} {n(o)},{n(y + H)} Z"')
        ny = y + .83 * H
        out = (f'{shape} fill="url(#{fill})" stroke="#000" stroke-width="1.6"/>'
               f'<ellipse cx="{n(hx)}" cy="{n(y + H / 2)}" rx="27" ry="74" fill="url(#hole{"L" if face == "l" else "R"})" stroke="#000" stroke-width="1.4"/>')
        if turn:
            self.add(f'<g transform="{turn}">{out}</g>', layer)
        else:
            self.add(out, layer)
            self.reach(*pts)
            self.number(nx, ny, k)

    def floor(self, cx: float, y: float, k: int, face: str = 'd', w: float = 280) -> None:
        """An interface seen from above: light goes down through it, or up if face is 'u'."""
        h, cut = 132.0, 32.0
        wide, slim = [(cx - w / 2, y), (cx + w / 2, y)], [(cx + w / 2 - cut, y + h), (cx - w / 2 + cut, y + h)]
        if face == 'u':
            wide, slim = [(cx - w / 2 + cut, y), (cx + w / 2 - cut, y)], [(cx + w / 2, y + h), (cx - w / 2, y + h)]
        pts = wide + slim
        self.add(f'<polygon points="{" ".join(f"{n(a)},{n(b)}" for a, b in pts)}" fill="url(#{"down" if face == "d" else "up"})" stroke="#000" stroke-width="1.6"/>'
                 f'<ellipse cx="{n(cx)}" cy="{n(y + h / 2)}" rx="{n(min(76, w * .26))}" ry="27" fill="url(#holeD)" stroke="#000" stroke-width="1.4"/>', 1.7)
        self.reach(*pts)
        self.number(cx + w / 2 - w * .155, y + h * (.34 if face == 'd' else .66), k)

    def stack(self, x: float, y: float, a: int, b: int, right: bool = False, size: float = 1.0) -> None:
        """A coalesced pair, one above the other. (x, y) is the middle of the join."""
        w, h, waist = 258.0 * size, 117.0 * size, 86.0 * size
        for sign, k in ((-1, a), (1, b)):
            e = y + sign * h
            self.add(f'<path d="M{n(x - w / 2)},{n(e)} H{n(x + w / 2)} Q{n(x + w / 2 - 8)},{n(y + sign * h * .4)} {n(x + waist)},{n(y)} H{n(x - waist)} '
                     f'Q{n(x - w / 2 + 8)},{n(y + sign * h * .4)} {n(x - w / 2)},{n(e)} Z" fill="url(#joinT)" stroke="#000" stroke-width="1.6"/>'
                     f'<ellipse cx="{n(x)}" cy="{n(y + sign * 57 * size)}" rx="{n(75 * size)}" ry="{n(27 * size)}" fill="url(#holeD)" stroke="#000" stroke-width="1.4"/>', 1)
            self.number(x + (98 if right else -96) * size, y + sign * 78 * size, k)
        self.reach((x - w / 2, y - h), (x + w / 2, y + h))
        self.double((x, y - 78 * size), (x, y + 78 * size))

    def pair(self, x: float, y: float, a: int, b: int, rows: Optional[List[Tuple[int, int]]] = None) -> None:
        """Coalesced pairs side by side, sharing the edge at x. More rows make one tall plate."""
        rows = rows or [(a, b)]
        two = len(rows) > 1
        w, h, step, ry, dip = (130.0, 402.0, 149.0, 53.0, 52.0) if two else (118.0, H, 0.0, 74.0, 44.0)
        y0 = y - h / 2
        for s in (-1, 1):
            self.add(f'<path d="M{n(x + s * w)},{n(y0)} Q{n(x + s * w * .42)},{n(y0 + 8)} {n(x)},{n(y0 + dip)} V{n(y0 + h - dip)} '
                     f'Q{n(x + s * w * .42)},{n(y0 + h - 8)} {n(x + s * w)},{n(y0 + h)} Z" fill="url(#joinL)" stroke="#000" stroke-width="1.6"/>', 1)
        self.reach((x - w, y0), (x + w, y0 + h))
        for i, (p, q) in enumerate(rows):
            yc = y + (i - (len(rows) - 1) / 2) * step
            for s, k in ((-1, p), (1, q)):
                self.add(f'<ellipse cx="{n(x + s * 62)}" cy="{n(yc)}" rx="26" ry="{n(ry)}" fill="url(#hole{"R" if s < 0 else "L"})" stroke="#000" stroke-width="1.4"/>', 1)
                self.number(x + s * (w - 27), yc + (0 if not two else (-68 if i == 0 else 68)) + (88 if not two else 0), k)
            self.double((x - 86, yc), (x + 86, yc))

    def ring(self, x: float, y: float, k: int, angle: float, size: float = 1.0) -> None:
        """A closed surface: an egg with its opening turned to `angle` (degrees, clockwise, 0 is right)."""
        a, b = 63.0 * size, 107.0 * size
        self.add(f'<g transform="translate({n(x)} {n(y)}) rotate({n(angle)}) scale({n(size)})">'
                 f'<ellipse rx="63" ry="107" fill="url(#ring)"/>'
                 f'<ellipse cx="17" rx="50" ry="99" fill="url(#rim)" clip-path="url(#egg)"/>'
                 f'<ellipse cx="21" rx="25" ry="74" fill="url(#holeR)" stroke="#000" stroke-width="1.4"/>'
                 f'<ellipse rx="63" ry="107" fill="none" stroke="#000" stroke-width="1.6"/></g>', 3)
        self.reach((x - b, y - b), (x + b, y + b))
        t = math.radians(angle)
        # The number sits on the closed side, toward the lower or outer end.
        lx, ly = -a * .42, b * .5 * (1 if math.cos(t) >= -.01 else -1)
        self.number(x + lx * math.cos(t) - ly * math.sin(t), y + lx * math.sin(t) + ly * math.cos(t), k)

    def image(self, x: float, y: float, rx: float, ry: float, label: str = '', turn: float = 0, layer: int = 2, at: Point = (0, 0)) -> None:
        self.add(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" transform="rotate({n(turn)} {n(x)} {n(y)})" '
                 f'fill="url(#{"image" if label else "imageV"})" stroke="#000" stroke-width="2.4" stroke-dasharray="11 7"/>', layer)
        self.reach((x - rx, y - ry), (x + rx, y + ry))
        if label:
            self.text(x + at[0], y + at[1], 'I', 26, label)

    # flows ---------------------------------------------------------------------

    def double(self, a: Point, b: Point, layer: int = 4, broken: Optional[Tuple[float, float]] = None) -> None:
        """The wide white arrow of a coalescence."""
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        turn = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        t, e, hw = 11.0, 38.0, 21.0
        if broken:
            p, q = broken
            shapes = [f'M0,0 L{n(e)},{n(-hw)} V{n(-t)} H{n(p)} V{n(t)} H{n(e)} V{n(hw)} Z',
                      f'M{n(length)},0 L{n(length - e)},{n(-hw)} V{n(-t)} H{n(q)} V{n(t)} H{n(length - e)} V{n(hw)} Z']
        else:
            shapes = [f'M0,0 L{n(e)},{n(-hw)} V{n(-t)} H{n(length - e)} V{n(-hw)} L{n(length)},0 L{n(length - e)},{n(hw)} V{n(t)} H{n(e)} V{n(hw)} Z']
        for d in shapes:
            self.add(f'<path transform="translate({n(a[0])} {n(a[1])}) rotate({n(turn)})" d="{d}" fill="#fff" stroke="#000" stroke-width="2.6" stroke-linejoin="miter"/>', layer)

    def arrowhead(self, tip: Point, angle: float, color: str = INK, layer: float = 4, size: float = 1.0) -> None:
        a, b, c = 36 * size, 13 * size, 26 * size
        self.add(f'<path transform="translate({n(tip[0])} {n(tip[1])}) rotate({n(angle)})" d="M0,0 L{n(-a)},{n(-b)} L{n(-c)},0 L{n(-a)},{n(b)} Z" fill="{color}"/>', layer)

    def line(self, *pts: Point, color: str = INK, dash: bool = False, layer: float = 4, heads: Sequence[float] = (1,), width: float = 3.4,
             size: float = 1.0) -> None:
        """A flow through the given points. heads: how far along each arrowhead has its tip."""
        self.curve(catmull(pts) if len(pts) > 2 else [(pts[0], pts[0], pts[1], pts[1])], color, dash, layer, heads, width, size)

    def curve(self, curve: Sequence[Tuple[Point, Point, Point, Point]], color: str = INK, dash: bool = False, layer: float = 4,
              heads: Sequence[float] = (1,), width: float = 3.4, size: float = 1.0) -> None:
        d = f'M{n(curve[0][0][0])},{n(curve[0][0][1])} ' + ' '.join(
            f'C{n(b[0])},{n(b[1])} {n(c[0])},{n(c[1])} {n(e[0])},{n(e[1])}' for _, b, c, e in curve)
        extra = ' stroke-dasharray="15 9"' if dash else ''
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{n(width)}"{extra}/>', layer)
        track = [bezier(seg, i / 24) for seg in curve for i in range(25)]
        self.reach(*track)
        lengths = [0.0]
        for p, q in zip(track, track[1:]):
            lengths.append(lengths[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        for h in heads:
            goal = h * lengths[-1]
            i = next(j for j, v in enumerate(lengths) if v >= goal - 1e-6)
            back = next((j for j in range(i, -1, -1) if lengths[i] - lengths[j] >= 22 * size), 0)
            (x0, y0), (x1, y1) = track[back], track[i]
            self.arrowhead((x1, y1), math.degrees(math.atan2(y1 - y0, x1 - x0)), '#333' if color.startswith('url') else color, layer, size)


def loop(a: float, b: float, y: float, top: float, out: float, out_b: Optional[float] = None) -> List[Tuple[Point, Point, Point, Point]]:
    """The return part of a circuit: from (a, y) out and round, along at `top`, and back in to (b, y)."""
    e = 1 if a > b else -1
    far = out if out_b is None else out_b
    bend = y + (top - y) * .5
    mid = (a + b) / 2
    return [((a, y), (a + e * out * .7, y + (top - y) * .06), (a + e * out, y + (top - y) * .24), (a + e * out, bend)),
            ((a + e * out, bend), (a + e * out, y + (top - y) * .86), (a - e * abs(a - b) * .12, top), (mid, top)),
            ((mid, top), (b + e * abs(a - b) * .12, top), (b - e * far, y + (top - y) * .86), (b - e * far, bend)),
            ((b - e * far, bend), (b - e * far, y + (top - y) * .24), (b - e * far * .7, y + (top - y) * .06), (b, y))]


def turned(curve: Sequence[Tuple[Point, Point, Point, Point]]) -> List[Tuple[Point, Point, Point, Point]]:
    return [seg[::-1] for seg in reversed(curve)]


def catmull(p: Sequence[Point], k: float = 6.0) -> List[Tuple[Point, Point, Point, Point]]:
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        out.append((b, (b[0] + (c[0] - a[0]) / k, b[1] + (c[1] - a[1]) / k), (c[0] - (d[0] - b[0]) / k, c[1] - (d[1] - b[1]) / k), c))
    return out


def bezier(s: Tuple[Point, Point, Point, Point], t: float) -> Point:
    u = 1 - t
    w = (u ** 3, 3 * u * u * t, 3 * u * t * t, t ** 3)
    return (sum(a * p[0] for a, p in zip(w, s)), sum(a * p[1] for a, p in zip(w, s)))


# --- passive view ---------------------------------------------------------------

Ellipse = Tuple[float, float, float, float]      # x, y, rx, ry in the unit disc of the space


def spots(members: Sequence[Centre], open_space: bool = False) -> Tuple[List[Tuple[Centre, Ellipse]], Point]:
    """Where the circles in one space go, and where the number of the circle around them goes."""
    held = [c for c in members if c.inside]
    free = sorted((c for c in members if not c.inside), key=lambda c: c.n)
    if len(members) == 1:
        c = members[0]
        gap = .05                                        # every number gets the same width of its own
        slot = (2 - gap * c.height) / (c.height + 1.2)
        rx = (2 - gap - slot) / 2
        return [(c, (gap + rx - 1, 0, rx, rx if c.inside else rx * 1.12))], (1 - slot / 2, 0)
    if len(members) == 2 and not held and open_space:
        return [(c, (x, 0, .25, .25)) for c, x in zip(free, (-.38, .38))], (0, 0)
    if len(members) == 2 and not held:
        return [(c, (-.22, y, .34, .38)) for c, y in zip(free, (-.45, .45))], (.52, 0)
    if len(members) == 2 and len(held) == 1:
        deep = held[0].height > 2 or len(held[0].inside) > 1
        x, r = (-.24, .66) if deep else (-.36, .56)
        return [(held[0], (x, 0, r, r * 1.12)), (free[0], (.69 if deep else .52, 0, .20 if deep else .24, .30 if deep else .34))], (.36, .74)
    if len(members) == 2:
        a, b = sorted(held, key=lambda c: -max(k.n for k in walk(c)))
        return [(a, (-.47, 0, .43, .62)), (b, (.47, 0, .43, .62))], (0, .82)
    if len(members) == 3 and not held and open_space:
        return [(c, (x, y, .25, .27)) for c, (x, y) in zip(free, ((0, -.5), (-.5, .34), (.5, .34)))], (0, 0)
    if len(members) == 3 and not held:
        return [(free[2], (-.46, 0, .25, .31)), (free[0], (.12, -.44, .25, .31)), (free[1], (.12, .44, .25, .31))], (.66, 0)
    if len(members) == 3 and len(held) == 1:
        if held[0].height > 3 or len(chain_of(held[0])[-1].inside) > 1 and held[0].height > 2 or len(held[0].inside) > 2:
            return [(held[0], (-.30, 0, .62, .72)), (free[0], (.61, -.45, .19, .26)), (free[1], (.61, .45, .19, .26))], (.84, 0)
        return [(held[0], (-.38, 0, .50, .62)), (free[0], (.44, -.46, .22, .29)), (free[1], (.44, .46, .22, .29))], (.80, 0)
    if len(members) == 3 and len(held) == 3:
        a, b, c = sorted(held, key=lambda c: -max(k.n for k in walk(c)))
        return [(a, (-.44, -.32, .40, .49)), (b, (.44, -.32, .40, .49)), (c, (0, .55, .41, .38))], (0, -.8)
    if len(members) == 3:
        a, b = sorted(held, key=lambda c: -max(k.n for k in walk(c)))
        return [(a, (-.46, -.12, .40, .60)), (b, (.46, -.12, .40, .60)), (free[0], (0, .70, .17, .22))], (0, -.8)
    if len(members) == 4 and not held:
        return [(c, (x, y, .20, .28)) for c, (x, y) in zip(free, ((-.37, -.42), (.37, -.42), (-.37, .42), (.37, .42)))], (0, 0)
    if len(members) == 4 and len(held) == 1 and (held[0].height > 2 or len(held[0].inside) > 1):
        return [(held[0], (-.34, -.10, .52, .62)), (free[0], (.58, -.42, .20, .28)), (free[1], (.40, .62, .18, .25)), (free[2], (.75, .29, .17, .24))], (0, .84)
    if len(members) == 4 and len(held) == 1:
        return [(held[0], (0, 0, .34, .40)), (free[0], (-.62, -.27, .16, .28)), (free[1], (-.62, .31, .16, .28)),
                (free[2], (.68, .02, .16, .28))], (0, .8)
    if len(members) == 4 and len(held) == 2:
        a, b = sorted(held, key=lambda c: -max(k.n for k in walk(c)))
        return [(a, (-.44, -.30, .40, .54)), (b, (.44, -.30, .40, .54)), (free[0], (-.26, .58, .19, .25)), (free[1], (.26, .58, .19, .25))], (0, .86)
    if len(members) == 5 and len(held) == 1:
        return [(held[0], (.41, .47, .32, .38)), (free[0], (-.18, -.26, .26, .17)), (free[1], (-.18, .22, .26, .17)),
                (free[2], (-.74, 0, .16, .28)), (free[3], (.44, -.46, .18, .29))], (.82, -.06)
    if len(members) == 6 and not held:
        return [(c, (x, y, .20, .25)) for c, (x, y) in zip(free, ((-.44, -.56), (-.72, .12), (-.22, .20), (.44, -.56), (.22, .20), (.72, .12)))], (0, .76)
    if len(members) == 5 and not held:
        at = {0: (-.18, -.20, .28, .17), 1: (-.15, .27, .28, .17), 2: (-.72, 0, .17, .29), 3: (.42, -.46, .17, .29), 4: (.39, .53, .17, .29)}
        return [(c, at[i]) for i, c in enumerate(free)], (.8, 0)
    raise NotImplementedError(f'{len(members)} centres in one space')


def walk(c: Centre) -> List[Centre]:
    return [c] + [k for i in c.inside for k in walk(i)]


def passive(term: Term, radius: float = 150) -> Drawing:
    d = Drawing()
    d.add(f'<circle r="{n(radius)}" fill="#808080" stroke="#000" stroke-width="2"/>', 0)
    d.reach((-radius, -radius), (radius, radius))

    def fill(members: Sequence[Centre], x: float, y: float, rx: float, ry: float, open_space: bool = False) -> Point:
        places, label = spots(members, open_space)
        for c, (px, py, a, b) in places:
            cx, cy, ax, ay = x + px * rx, y + py * ry, a * abs(rx), b * ry
            d.add(f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(ax)}" ry="{n(ay)}" fill="#fff" stroke="#000" stroke-width="1.8"/>', 1)
            tx, ty = (cx, cy)
            if c.inside:
                # Of two that face each other the second is the mirror image of the first.
                lx, ly = fill(c.inside, cx, cy, -ax if len(members) == 2 and a > .3 and px > 0 else ax, ay)
                tx, ty = lx, ly
            d.add(f'<text x="{n(tx)}" y="{n(ty + 11.5)}" text-anchor="middle" font-size="33" {FONT}>{c.n}</text>', 2)
        return x + label[0] * rx, y + label[1] * ry

    if len(term) == 1:
        # Everything is in one circle: D is only the dark ring around it.
        r = radius * .82
        d.add(f'<circle r="{n(r)}" fill="#fff" stroke="#000" stroke-width="1.8"/>', 1)
        x, y = fill(term[0].inside, 0, 0, r, r) if term[0].inside else (0, 0)
        d.add(f'<text x="{n(x)}" y="{n(y + 11.5)}" text-anchor="middle" font-size="33" {FONT}>{term[0].n}</text>', 2)
    else:
        fill(term, 0, 0, radius, radius, open_space=True)
    return d


# --- active view ----------------------------------------------------------------

YC = H / 2                       # the height light crosses a row at
FADE_UP, FADE_DOWN = 'url(#fadeU)', 'url(#fadeV)'
AWAY, AWAY_X, AWAY_L = 'url(#away)', 'url(#awayX)', 'url(#awayL)'


def paths(a: Analysis) -> Dict[Tuple[int, ...], str]:
    return {r.path: r.label for r in a.relations}


def chain_of(c: Centre) -> List[Centre]:
    """c and what is in it, outermost first, for as long as there is only one thing inside."""
    out = [c]
    while len(out[-1].inside) == 1:
        out.append(out[-1].inside[0])
    return out


class Row:
    """Plates in a line: `left` sends light right, `right` sends it left. Both innermost first."""

    def __init__(self, d: Drawing, left: Sequence[int], right: Sequence[int], gap: float = GAP, joined: bool = False) -> None:
        self.d, self.left, self.right = d, list(left), list(right)
        self.at: Dict[int, Tuple[float, str]] = {}
        for i, k in enumerate(self.left):
            self.at[k] = (i * W, 'r')
            d.plate(i * W, 0, k, 'r', front=i == len(self.left) - 1, layer=1.6 if joined and i == len(self.left) - 1 else 1, book=joined and i == len(self.left) - 1)
        self.gap0 = len(self.left) * W
        self.gap1 = self.gap0 + (gap if self.right else 0)
        for i, k in enumerate(reversed(self.right)):
            self.at[k] = (self.gap1 + i * W, 'l')
        # The outer plate is in front, so the inner ones are drawn first.
        for i, k in enumerate(self.right):
            d.plate(self.at[k][0], 0, k, 'l', front=k == self.right[-1], layer=1.6 if joined and k == self.right[-1] else 1, book=joined and k == self.right[-1])
        self.end = self.gap1 + len(self.right) * W

    def hole(self, k: int) -> float:
        x, face = self.at[k]
        return x + (.49 if face == 'r' else .51) * W

    def through(self, seq: Sequence[int], y: float, head: bool = True, start: float = 0, color: str = INK) -> None:
        """The visible parts of a line going through these plates in this order."""
        ks = [k for k in seq if k in self.at]
        for a, b in zip(ks, ks[1:]):
            (xa, fa), (xb, fb) = self.at[a], self.at[b]
            s = 1 if xb > xa else -1
            x0 = self.hole(a) - s * 24
            if (s > 0) != (fa == 'r'):
                x0 = xa + (W if s > 0 else 0)
            x1 = self.hole(b) + s * 22
            if (s > 0) == (fb == 'r'):
                x1 = xb + (0 if s > 0 else W)
            self.d.line((x0, y), (x1, y), heads=(1,) if head else (), color=color)

    def over(self, y: float, label: str, up: bool, rise: float = 0, x0: Optional[float] = None, x1: Optional[float] = None,
             color: str = '', dash: bool = False, tag: float = .36, head: float = .5, reverse: bool = False, head_x: Optional[float] = None, layer: float = 0,
             near: Optional[float] = None) -> None:
        """
        The return part of a loop, outside the plates. Above it runs right to left, below
        it runs left to right: the light inside goes the other way.
        """
        a, b = self.end if x1 is None else x1, 0.0 if x0 is None else x0
        s = -1 if up else 1
        top = (0 if up else H) + s * (62 + rise)
        out = 84 + rise * .4
        curve = loop(a, b, y, top, near if near and up else out, near if near and not up else out)
        if not up:
            curve = turned(curve)
        if head_x is not None:                           # the arrowhead must show beside what covers the line
            track = [bezier(c, j / 24) for c in curve for j in range(25)]
            cut = next(j for j in range(len(track) // 4, len(track)) if track[j][0] >= head_x)
            run = [math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(track, track[1:])]
            head = sum(run[:cut]) / sum(run)
        self.d.curve(turned(curve) if reverse else curve, color=color or (FADE_UP if up else FADE_DOWN), dash=dash, heads=(head,), layer=layer)
        i, t = divmod((tag if not up else 1 - tag) * len(curve), 1)
        x, yy = bezier(curve[min(int(i), len(curve) - 1)], t)
        self.d.tag(x, yy, label)

    def levels(self, enclosed: bool = False, above: bool = False) -> None:
        """L0, L1 ... from each side in. The right-hand ones carry a prime; above: put them over the plates."""
        d = self.d
        d.level(-40, H - 28, '0')
        for i in range(1, len(self.left) + (1 if enclosed else 0)):
            d.level(i * W - (68 if above else 34), H + (14 if above else 20), str(i))
        for i in range(1, len(self.right) + (1 if enclosed else 0)):
            d.level(self.end - i * W + (94 if above else 40), -22 if above else H + 20, str(i) if above else f'{i}\u2032')
        if self.right:
            d.level(self.end + (56 if above else 44), 22 if above else H - 28, '0')


def projections(d: Drawing, row: Row, floors: Sequence[int], ways: Sequence[Tuple[Sequence[int], float, str]], name: Dict, named: bool = False,
                answer: Optional['Answer'] = None) -> None:
    """Lines that turn down in the gap and go out through the plates below. ways: (path in the row, y, side)."""
    if answer:
        answer.draw(d, row, floors, ways, name)
        return
    mid = (row.gap0 + row.gap1) / 2
    y = H + 46
    lefts = [w for w in ways if w[2] == 'l']
    rights = [w for w in ways if w[2] == 'r']
    xs = {}
    step, half = (34, 17) if named else (22, 13)
    for i, w in enumerate(lefts):
        xs[w[0][0]] = mid - half - step * (len(lefts) - 1 - i)
    for i, w in enumerate(rights):
        xs[w[0][0]] = mid + half + step * i
    for seq, h, side in ways:
        s = 1 if side == 'l' else -1
        inner = [k for k in seq if k in row.at]
        row.through(inner, h, head=False)
        x0 = row.hole(inner[-1]) - s * 24
        x = xs[seq[0]]
        r = 26
        d.line((x0, h), (x - s * r, h), heads=())
        d.add(f'<path d="M{n(x - s * r)},{n(h)} Q{n(x)},{n(h)} {n(x)},{n(h + r)} V{n(y)}" fill="none" stroke="#000" stroke-width="3.4"/>', 4)
    for i, k in enumerate(floors):
        d.floor(mid, y + i * 132, k)
        for x in xs.values():
            d.line((x, y + i * 132 + 42), (x, y + (i + 1) * 132), heads=())
    bottom = y + len(floors) * 132
    for x in xs.values():
        d.line((x, bottom), (x, bottom + 56), size=.9)
    if named:
        for seq, _, _ in ways:
            d.text(xs[seq[0]], bottom + 78, 'P', 24, name[(*seq, *floors)][1:])
    d.level(max(xs.values()) + 46, bottom + 30, 'D')


def half_loops(d: Drawing, seam: float, upper: str, lower: str, shift: float) -> None:
    """R1 and R2 of two walls that partly coalesce: dashed, one above and one below, with no direction."""
    for s, label in ((-1, upper), (1, lower)):
        d.curve(loop(seam + W, seam - W, YC + s * 22, YC + s * 148, 27), heads=(), dash=True, width=3, layer=1.4)
        d.tag(seam + (shift if s > 0 else 0), YC + s * (148 if not shift or s < 0 else 146), label)


def draw_chain(d: Drawing, ks: Sequence[int]) -> None:
    row = Row(d, ks, [])
    row.through(ks, YC)
    d.line((-78, YC), (4, YC), heads=())
    d.line((row.hole(ks[-1]) - 24, YC), (row.end + 78, YC))
    row.levels()
    d.level(row.end + 40, H - 40, 'D')


def draw_row(d: Drawing, a: Analysis, left: List[int], right: List[int], floors: List[int], answer: Optional['Answer'] = None) -> Row:
    """Two chains facing: Terms 5 and 8, and 3 when the walls coalesce."""
    name = paths(a)
    joined = any(r.kind == 'coalescence' for r in a.relations)
    row = Row(d, left, right, gap=0 if joined else 150 if answer else 96 if floors else 0 if len(left + right) == 3 else GAP, joined=joined)
    there, back = tuple(left + right[::-1]), tuple(right + left[::-1])
    step = 46 if joined else 42 if answer else 34
    row.through(there, YC - step)
    row.through(back, YC + step)
    row.over(YC - step, name[there], up=True, rise=70 if joined else 0, tag=.68 if joined else .36, color=INK if joined else '')
    if joined:
        row.over(YC + step, name[back], up=False, rise=70, tag=.32, color=INK, head_x=row.gap0 - 150 if floors else None)
        inner_l, inner_r = left[-1], right[-1]
        seam = row.gap0
        d.double((row.hole(inner_l) - 24, YC), (row.hole(inner_r) + 24, YC))
        half_loops(d, seam, name[(inner_l, inner_r)], name[(inner_r, inner_l)], -66 if floors else 0)
        # Each wall takes in what the other holds.
        row.through([left[-1], *left[:-1][::-1]], YC)
        row.through([right[-1], *right[:-1][::-1]], YC)
        row.over(YC, name[(inner_r, *left[::-1])], up=True, rise=22, x0=0, x1=row.at[inner_r][0] + W, color=SOFT, tag=.36, head=.5, reverse=True, layer=1.5, near=48)
        row.over(YC, name[(inner_l, *right[::-1])], up=False, rise=22, x0=row.at[inner_l][0], x1=row.end, color=SOFT, tag=.64, head=.45 if floors else .5, reverse=True, layer=1.5, near=48)
    else:
        row.over(YC + step, name[back], up=False, head=.46, head_x=(row.gap0 + row.gap1) / 2 - 172 if floors else None)
    row.levels(enclosed=bool(floors) and not joined, above=joined)
    if floors:
        apart = 18 if joined else 14 if answer else 0
        ways = [(left, YC - apart, 'l'), (right, YC + (apart if joined else -apart), 'r')]
        projections(d, row, floors, ways, name, answer=answer)
        if answer:
            return row
        for seq, x, y, s in ((left, 0, ways[0][1], -1), (right, row.end, ways[1][1], 1)):
            stub = 88 if joined else 46                  # past the loops that start beside it
            d.line((x + s * stub, y), (x, y), heads=())
            d.text(x + s * (stub + 28), y, 'P', 30, name[tuple(seq) + tuple(floors)][1:])
    else:
        d.level((row.gap0 + row.gap1) / 2, H - 44 if joined else H + 20, 'D')
    return row


def draw_stack_chain(d: Drawing, a: Analysis, pair: List[int], ks: List[int]) -> None:
    """A coalesced pair inside one or more centres: Term 7."""
    name = paths(a)
    row = Row(d, ks, [])
    x = -186.0
    d.stack(x, YC, *pair)
    for dx, out, up in ((-14, 226, False), (-4, 208, True)):
        pts = [(x + dx, YC - 117), (x - 48 + dx, YC - 180), (x - out * .62, YC - 172), (x - out + 8, YC - 90), (x - out, YC)]
        pts += [(px, 2 * YC - py) for px, py in pts[-2::-1]]
        d.line(*(pts[::-1] if up else pts), heads=(.55,), color=AWAY_L, layer=0)
    for s in (-1, 1):
        y = YC + s * 34
        d.line((x + 8, YC + s * 117), (x + 30, YC + s * 166), (x + 92, YC + s * 182), (x + 146, YC + s * 140), (x + 158, YC + s * 84), (0, y), heads=(.62,), layer=0)
        row.through(ks, y)
        d.line((row.hole(ks[-1]) - 24, y), (row.end + 62, y))
        if len(ks) > 2:                                  # Term 7 itself has no letters here
            d.text(row.end + 90, y, 'P', 26, name[(pair[(s + 1) // 2], *ks)][1:])
    d.level(x - 100, YC - 146, '0')
    d.level(x - 100, YC + 148, '0')
    d.level(x - 150, YC, '1')
    for i in range(1, len(ks)):
        d.level(i * W - 34, H + 20, f'{i}\u2032')
    d.level(row.end + 40, H - 34, 'D')


def draw_stack_row(d: Drawing, a: Analysis, pair: List[int], left: List[int], right: List[int], floors: List[int],
                   answer: Optional['Answer'] = None) -> None:
    """A coalesced pair behind a wall that faces something: Term 4."""
    name = paths(a)
    joined = any(r.kind == 'coalescence' for r in a.relations)
    row = Row(d, left, right, gap=0 if joined else 160 if answer else 132 if floors else GAP, joined=joined)
    x = -226.0 if joined or floors else -186.0
    d.stack(x, YC, *pair)
    top, low = pair
    far = tuple(right[::-1])
    enters = next(r for r in a.relations if r.kind == 'whole' and r.path[0] == right[0])
    into = enters.path[-1]
    end = row.end

    def curl(s: int, y: float, big: float = 1.0, color: str = SOFT) -> None:
        d.line((x + 6, YC + s * 117), (x + 30 * big, YC + s * (126 + 40 * big)), (x + 84 * big, YC + s * (120 + 34 * big)), (x + 112, YC + s * 92), (0, y),
               heads=(.34,), color=color, layer=0)

    lines = 50 if joined or floors else 44
    far_up = 34 if joined else 0                         # room for the transfers below these
    for s, k in ((-1, top), (1, low)):
        y = YC + s * lines
        row.through((*left, *far), y)
        curl(s, y)
        pts = [(end, y), (end + 88, y + s * 34), (end + 62, YC + s * (176 + far_up)), ((x + end) / 2, YC + s * (204 + far_up)), (x + 44, YC + s * (200 + far_up)), (x + 10, YC + s * (178 + far_up * .6)), (x + 2, YC + s * 117)]
        d.line(*pts, heads=(.72,), color=SOFT, layer=0)
        d.tag((x + end) / 2 + (40 if s < 0 or not floors else 236 if joined else -150), YC + s * (204 + far_up), name[(k, *left, *far)])
    # What comes in completes in one of the pair.
    y = YC if not joined else YC - 20
    row.through(tuple(right) + tuple(left[::-1]), y)
    hole = YC + (-57 if into == top else 57)
    d.line((0, y), (x + 66, y + (hole - y) * .45), (x + 14, hole + 2), heads=(.62,), color=INK)
    s = -1 if into == top else 1
    pts = [(x - 8, YC + s * 117), (x - 14, YC + s * 200), (x + 46, YC + s * (246 + far_up)), ((x + end) / 2, YC + s * (252 + far_up)), (end + 44, YC + s * (236 + far_up)), (end + 132, YC + s * 150), (end + 112, y + s * 16), (end + 2, y)]
    d.line(*pts, heads=(.45, 1), layer=0)
    d.tag(end + 136, YC + s * 124, name[enters.path])
    if joined:
        inner = left[-1]
        wall = right[-1]
        seam = row.gap0
        d.double((row.hole(inner) - 24, YC + 4), (row.hole(wall) + 24, YC + 4))
        half_loops(d, seam, name[(wall, inner)], name[(inner, wall)], 88 if floors else 0)
        # The transfers: the near wall takes in what the far one holds, and the far wall takes in the pair.
        row.through([wall, *right[:-1][::-1]], YC + 20)
        d.line((end, YC + 20), (end + 58, YC + 42), (end + 60, YC + 118), (end - 60, YC + 172), (seam, YC + 176), (row.at[inner][0] - 34, YC + 130), (row.at[inner][0] - 20, YC + 44), (row.at[inner][0] + 2, YC + 32),
               heads=(.5,), color=SOFT, layer=1.5)
        d.tag(end + 44, YC + 122, name[(inner, *right[::-1])])
        after = row.at[wall][0] + W
        for s, k in ((-1, top), (1, low)):
            hole = YC + s * 57
            d.line((row.at[inner][0], YC + s * 6 + 4), (x + 92, YC + s * 26), (x + 26, hole), heads=(1,), color=SOFT)
            d.line((x - 2, YC + s * 117), (x + 12, YC + s * 164), (x + 70, YC + s * 182), (seam - 20, YC + s * 190), (after + 6, YC + s * 164), (after + 30, YC + s * 96), (after, YC + s * 34),
                   heads=(.4,), color=SOFT, layer=1.5)
            d.tag(x + 112, YC + s * 184, name[(wall, inner, k)])
    if floors:
        ways = [((top, *left), YC - 25, 'l'), ((low, *left), YC + 25, 'l'), (tuple(right), YC + 25, 'r')]
        if answer:
            answer.stack = x
        projections(d, row, floors, ways, name, named=True, answer=answer)
        for s in (-1, 1):
            y = YC + s * 25
            d.line((x + 40, YC + s * 57), (x + 110, YC + s * 40), (0, y), heads=())
        if not answer:
            d.line((end + 46, YC + 25), (end, YC + 25), heads=())
    d.level(x - 100, YC - 146, '0')
    d.level(x - 100, YC + 148, '0')
    d.level(x - 158, YC, '1')
    for i in range(1, len(left) + (1 if floors else 0)):
        d.level(*((-26, H - 6) if joined and floors else (i * W - 34, H + 20)), f'{i}\u2032')
    for i in range(1, len(right)):
        d.level(end - i * W + (62 if joined else 40), H + (6 if joined else 20), str(i))
    d.level(end + 40, YC - 92, '0')
    if not floors:
        d.level((row.gap0 + row.gap1) / 2, H - 44 if joined else H + 20, 'D')


# rings --------------------------------------------------------------------------

def polar(r: float, deg: float, cx: float = 0, cy: float = 0) -> Point:
    return cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))


class Triad:
    """
    Three rings facing one another. `where` gives each its direction from the middle, in
    degrees clockwise from the right. Whatever a ring holds stands behind it as plates.
    """
    R = 168.0

    def __init__(self, d: Drawing, members: Dict[int, Centre], where: Dict[int, float]) -> None:
        self.d, self.where, self.members = d, where, members
        self.back: Dict[int, Point] = {}
        for k, deg in where.items():
            x, y = polar(self.R, deg)
            d.ring(x, y, k, deg + 180)
            held = chain_of(members[k])[1:]
            self.back[k] = polar(self.R + 66, deg)
            for i, c in enumerate(held):
                if len(c.inside) > 1:
                    break
                self.behind(k, i, c.n)
        ks = list(where)
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                self.link(a, b)

    def mouth(self, k: int, toward: Optional[int] = None, along: float = 0) -> Point:
        """A point on the lip of a ring's hole, on the side of the ring `toward`."""
        x, y = polar(self.R - 24, self.where[k])
        if toward is None:
            return x, y
        s = 1 if (self.where[toward] - self.where[k]) % 360 < 180 else -1
        t = math.radians(self.where[k] + 90)
        return x + s * along * math.cos(t), y + s * along * math.sin(t)

    def behind(self, k: int, i: int, c: int) -> None:
        deg, f = self.where[k], .82
        at = self.R + 63 + 36 + i * W * f
        x, y = polar(at, deg)
        self.d.plate(-W / 2, -H / 2, c, 'r', front=False, turn=f'translate({n(x)} {n(y)}) rotate({n(deg + 180)}) scale({f})', layer=1 - i * .1)
        turn = math.radians(deg + 180)

        def spot(px: float, py: float) -> Point:
            return x + f * (px * math.cos(turn) - py * math.sin(turn)), y + f * (px * math.sin(turn) + py * math.cos(turn))
        self.d.reach(*(spot(px, py) for px in (-W / 2, W / 2) for py in (-H / 2, H / 2)))
        self.d.number(*spot(-W * .31, (1 if math.cos(turn) >= 0 else -1) * H * .33), c)
        self.back[k] = polar(at + W * f / 2, deg)
        self.d.line(polar(at + 14, deg), polar(self.R + (62 if i == 0 else 63 + 36 + (i - .5) * W * f), deg), layer=2, size=.9)

    def side(self, a: Point, b: Point, off: float) -> Tuple[Point, Point]:
        """The segment a-b moved off to the side away from the middle."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy)
        nx, ny = -dy / l, dx / l
        if nx * (a[0] + b[0]) + ny * (a[1] + b[1]) < 0:
            nx, ny = -nx, -ny
        return (a[0] + nx * off, a[1] + ny * off), (b[0] + nx * off, b[1] + ny * off)

    @staticmethod
    def bow(a: Point, b: Point) -> Point:
        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        k = 1 - 11 / max(math.hypot(x, y), 11.0)
        return x * k, y * k

    def across(self, a: int, b: int, off: float, along: float, **style) -> None:
        p, q = self.side(self.mouth(a, b, along), self.mouth(b, a, along), off)
        self.d.line(p, self.bow(p, q), q, **style)

    def outward(self, a: int, b: int) -> bool:
        """Whether a -> b runs with the outer lines, which all go round one way (anticlockwise)."""
        return (self.where[b] - self.where[a]) % 360 > 180

    def link(self, a: int, b: int) -> None:
        """The double identity: a line each way through the rings, and one each way round outside."""
        if not self.outward(a, b):
            a, b = b, a
        self.across(a, b, 8, 32, heads=(.78,), width=2.6, size=.7)
        self.across(b, a, -8, 24, heads=(.78,), width=2.6, size=.7)
        da, db = self.where[b], self.where[a]
        db = da + (db - da) % 360
        for far, spread in ((2.26, 9), (2.44, 17)):
            self.d.curve([(polar(self.R + 56, da + spread), polar(self.R * far, da + 25), polar(self.R * far, db - 25), polar(self.R + 56, db - spread))],
                         heads=(), color=AWAY, width=2.8, layer=1.5)

    def extra(self, a: int, b: int) -> None:
        """A further line laid over the triad, for what comes from behind a ring."""
        out = self.outward(a, b)
        self.across(a, b, 24 if out else -24, 40 if out else 16, heads=(.84,), width=3, size=.8)


def corner(d: Drawing, m: Point, y: float, x0: float) -> None:
    """From a ring's hole down or up to the height y, then along to x0."""
    s = 1 if m[1] < y else -1
    x = m[0] - 36
    d.curve([(m, m, (x, y - s * 34), (x, y - s * 26)), ((x, y - s * 26), (x, y - s * 6), (x + 6, y), (x + 26, y)), ((x + 26, y), (x + 26, y), (x0, y), (x0, y))],
            heads=(), layer=3)


def draw_triad(d: Drawing, a: Analysis, members: Sequence[Centre], out: List[int]) -> None:
    """Terms 2 and 6: three rings, and plates to the right when something is around them."""
    by = {c.n: c for c in members}
    held = sorted((c for c in members if c.inside), key=lambda c: -max(k.n for k in walk(c)))
    free = sorted((c.n for c in members if not c.inside))
    if out:
        left = held[0].n if held else max(by)
        rest = [k for k in sorted(by) if k != left]
        where = {left: 180.0, rest[0]: -60.0, rest[1]: 60.0}
    elif len(held) == 2:
        where = {held[0].n: -150.0, held[1].n: -30.0, free[0]: 90.0}
    else:
        order = sorted(free) if held else sorted(by)
        first = held[0].n if held else order.pop(0)
        where = {first: -150.0, order[0]: -30.0, order[1]: 90.0} if held else {first: -90.0, order[0]: 150.0, order[1]: 30.0}
        lead = [r.path[-1] for r in a.relations if r.kind == 'whole']
        if lead and lead[0] == order[1]:
            where = {first: -150.0, order[1]: -30.0, order[0]: 90.0}
    t = Triad(d, by, where)
    wholes = [r for r in a.relations if r.kind == 'whole']
    for i, r in enumerate(wholes):
        start = next(k for k in by if k in r.path and any(c.n == r.path[0] for c in walk(by[k])))
        end = next(k for k in by if k in r.path and k != start)
        t.extra(start, end)
        p, q = t.back[end], t.back[start]
        if where[start] == 180.0:                       # held on the left, plates on the right
            pts = [q, (q[0] - 34, q[1] - 60), (q[0] + 30, q[1] - 226), (p[0] - 190, p[1] - 112), (p[0] - 30, p[1] - 80), p]
            tag = (q[0] + 66, q[1] - 252)
            d.line(*pts[::-1], heads=(.5,), color=FADE_UP, layer=0)
            d.tag(*tag, r.label)
        else:
            h = -372 - 62 * i
            s = 1 if p[0] > q[0] else -1
            wide = 60 * i                                # the second runs outside the first all the way
            if len(chain_of(by[start])) > 3:                 # a long chain: come in from beyond its end
                h = q[1] - 236
            pts = [p, (p[0] + s * (40 + wide), p[1] - 74), (p[0] + s * (wide - 4), h + 74 + wide * .3), ((p[0] + q[0]) / 2, h), (q[0] + s * (10 - wide), h + 62 + wide * .3), (q[0] - s * (34 + wide), q[1] - 50), q]
            far = i == 0 and len(chain_of(by[end])) > 2      # two circuits leave the end of one long chain
            if far:
                pts[1:4] = [(p[0] + s * 46, p[1] - 60), (p[0] - s * 20, h + 30), ((p[0] + q[0]) / 2, h - 14)]
            d.line(*pts, heads=(.5,), color=FADE_UP if i == 0 else INK, layer=0)
            d.tag(*((p[0] - s * 20, h + 30) if far else (p[0] + s * (30 + wide * 1.05), h + 112 + wide * .35)), r.label)
    if out:
        x0 = 336.0
        order = [k for k in where if where[k] == 180.0] + [k for k in where if where[k] != 180.0]
        rows = {order[0]: 0.0, order[1]: -28.0, order[2]: 28.0}
        for i, k in enumerate(out):
            d.plate(x0 + i * W, -H / 2, k, 'r', front=i == len(out) - 1)
        hole = [x0 + i * W + .49 * W for i in range(len(out))]
        end = x0 + len(out) * W
        for k, y in rows.items():
            m = t.mouth(k)
            if y == 0:
                d.line(m, (x0, 0), heads=(), layer=3)
            else:
                corner(d, m, y, x0)
            for i in range(len(out)):
                last = i == len(out) - 1
                d.line((hole[i] - 24, y), (end + (86 if y == 0 else 58) if last else x0 + (i + 1) * W, y), size=.9)
            deg = where[k]
            b = polar(t.R + 62, deg) if not by[k].inside else t.back[k]
            e = (b[0] + 44 * math.cos(math.radians(deg)), b[1] + 44 * math.sin(math.radians(deg)))
            d.line(e, b, heads=(), layer=2)
            source = next(r for r in a.relations if r.kind == 'projection' and k in r.path)
            d.text(e[0] + 26 * math.cos(math.radians(deg)), e[1] + 26 * math.sin(math.radians(deg)), 'P', 30, source.label[1:])
        for i in range(len(out)):
            d.level(x0 + i * W - (34 if i else 10), H / 2 + 22, str(i + 1))
        d.level(end + 40, H / 2 - 34, 'D')
    else:
        d.level(0, 14, 'D')
    ring_levels(d, t)


def ring_levels(d: Drawing, t: Triad) -> None:
    """L0 behind each ring, or behind what it holds; then the level between that and the ring."""
    for k, deg in t.where.items():
        x, y = t.back[k]
        far = math.hypot(x, y)
        turn = {180.0: -1, -150.0: -1, -30.0: 1, -60.0: 1, 90.0: 1}.get(deg, 0)
        if t.members[k].inside:
            deep = len(chain_of(t.members[k])) - 1
            d.level(*polar(t.R + 72, deg + turn * 28), str(deep))
            for i in range(1, deep):
                d.level(*polar(t.R + 72 + 122 * (deep - i), deg - turn * 24), str(i))
            d.level(*polar(far + 48, deg + turn * {180.0: 13, 90.0: 27}.get(deg, 16)), '0')
        elif deg in (-60.0, 60.0):
            d.level(206, 216 * (1 if deg > 0 else -1), '0')
        elif deg == 180.0:
            d.level(x - 42, 62, '0')
        elif deg == -30.0:
            d.level(*polar(far + 52, -22), '0')
        else:
            d.level(*polar(far + 34, deg), '0')


# the rest ----------------------------------------------------------------------

def draw_pairs(d: Drawing, a: Analysis, rows: List[Tuple[int, int]], floors: List[int], answer: Optional['Answer'] = None) -> None:
    """Two pairs across the Perceptual Axis: Term 1. With one row, System 2's subjective mode."""
    two = len(rows) > 1
    d.pair(0, 0, 0, 0, rows)
    if not two:
        (p, q), = rows
        for up, y in ((True, -22), (False, 22)):
            s = -1 if up else 1
            pts = [(118, y), (190, y + s * 44), (150, s * 158), (0, s * 188), (-150, s * 158), (-190, y + s * 44), (-118, y)]
            d.line(*(pts if up else pts[::-1]), heads=(.5,), color=FADE_UP if up else FADE_DOWN, layer=0)
            d.tag(-128, s * 172, 'R1' if up else 'R2')
        d.level(-150, 92, '0')
        d.level(152, 92, '0')
        d.level(0, H / 2 + 10, 'D')
        return
    for s in (-1, 1):
        for out, up in ((124, s < 0), (74, s > 0)):
            pts = [(s * 130, -70), (s * (130 + out * .55), -52), (s * (130 + out), 0), (s * (130 + out * .55), 52), (s * 130, 70)]
            d.line(*(pts[::-1] if up else pts), heads=(.78,), color=AWAY_X, layer=0, size=.9)
        d.level(s * 164, 0, '0')
    for i, word in enumerate(('Perceptual', 'Axis')):
        d.text(86, -318 + i * 28, word, 25, plain=True)
    d.line((62, -274), (6, -274), size=.55, width=1.8)
    d.add('<path d="M0,-326 V-152" stroke="#000" stroke-width="2" stroke-dasharray="14 5 3 5" fill="none"/>', 0)
    for s, word in ((-1, 'Subjective'), (1, 'Objective')):
        d.text(s * 142, -230, word, 27)
        d.line((s * 14, -230), (s * 62, -230), size=.7, width=2.6)
    if not floors:
        d.level(0, 196, 'D')
        return
    top = 278.0
    for s, (hi, lo) in ((-1, (rows[0][0], rows[1][0])), (1, (rows[0][1], rows[1][1]))):
        d.line((s * 130, -78), (s * 250, -62), (s * 312, 20), (s * 312, 100), (s * 268, 180), (s * 150, 222), (s * 84, 238), (s * 54, top - 2), heads=(.34, 1), dash=True, color=SOFT, layer=0)
        d.line((s * 130, 78), (s * 188, 100), (s * 204, 140), (s * 168, 186), (s * 96, 212), (s * 38, 230), (s * 22, top - 2), heads=(.34, 1), dash=True, color=SOFT, layer=0)
    for i, k in enumerate(floors):
        d.floor(0, top + i * 132, k, w=262)
        for x in (-54, -22, 22, 54):
            d.line((x, top + i * 132 + 48), (x, top + (i + 1) * 132), heads=())
    end = top + 132 * len(floors)
    if answer:
        answer.under_pairs(d, a, rows, end)
        return
    name = {r.path[0]: r.label for r in a.relations if r.kind == 'projection'}
    for x, k, long in ((-54, rows[0][0], 0), (-22, rows[1][0], 40), (22, rows[1][1], 40), (54, rows[0][1], 0)):
        d.line((x, end), (x, end + 54 + long), size=.85)
        d.text(x + (-30 if x < 0 else 30), end + 36 + long * 1.3, 'P', 30, name[k][1:])
    d.level(0, end + 28, 'D')


def draw_two_pairs_apart(d: Drawing, a: Analysis, held: Centre, facing: int, pair: Tuple[int, int]) -> None:
    """5T1-2: a wall between two centres that a coalesced pair holds together. Campbell's own layout."""
    name = paths(a)
    left = [c.n for c in chain_of(held)][::-1]
    row = Row(d, left, [facing], gap=12)
    wall = left[-1]
    there, back = tuple(left + [facing]), tuple([facing] + left[::-1])
    row.through(there, YC - 34)
    row.through(back, YC + 34)
    row.over(YC - 34, name[there], up=True)
    row.over(YC + 34, name[back], up=False, head=.48)
    ix = row.gap0 - 21
    d.image(ix, YC - 6, 57, 157)
    hx = row.hole(wall)
    d.add(f'<ellipse cx="{n(hx)}" cy="{n(YC)}" rx="27" ry="74" fill="url(#holeR)" stroke="#000" stroke-width="1.4"/>', 2)
    x0 = row.hole(left[0]) - 26
    d.double((x0, YC), (row.hole(facing) + 26, YC), broken=(row.at[wall][0] - x0 - 2, hx - 26 - x0))
    d.line((row.gap0 + 170, -152), (ix + 22, YC - 6 - 148), size=.6, width=2.4)
    d.text(row.gap0 + 236, -168, 'Virtual Image', 21)
    mid, py = (row.end) / 2 + 30, 486.0
    d.pair(mid, py, *pair)
    end = row.end
    for s, x, px in ((-1, 0.0, mid - 118), (1, end, mid + 118)):
        outer = [(x, YC - 4), (x + s * 130, YC + 48), (x + s * 210, YC + 150), (x + s * 172, YC + 262), (x + s * 40, YC + 330), (px, py - 6)]
        inner = [(px, py - 12), (x + s * 50, YC + 310), (x + s * 150, YC + 236), (x + s * 166, YC + 150), (x + s * 110, YC + 54), (x, YC + 4)]
        d.line(*(outer if s < 0 else outer[::-1]), heads=(.42 if s < 0 else .5,), layer=0)
        d.line(*(inner if s < 0 else inner[::-1]), heads=(.62 if s < 0 else .42,), layer=0)
        d.tag(x + s * 146, YC + 262, name[next(r.path for r in a.relations if r.kind == 'bipolar')])
        d.level(px + s * 30, py + 78, '0')
    for out, up in ((96, True), (74, False)):
        pts = [(mid - 118, py + 8), (mid - 118 - out, py + 86), (mid - 118 - out * .7, py + 154), (mid, py + 206 - (0 if up else 24)), (mid + 118 + out * .7, py + 154), (mid + 118 + out, py + 86), (mid + 118, py + 8)]
        d.line(*(pts if up else pts[::-1]), heads=(.55,), color=FADE_DOWN, layer=0)
    d.level(mid, py + H / 2 + 6, '1')
    row.levels()
    d.level(row.gap0 - 62, H + 26, str(len(left)))
    d.level(end - W + 40, H + 14, '1\u2032')


def draw_five(d: Drawing, a: Analysis, pair: Tuple[int, int], ring: Tuple[int, int, int]) -> None:
    """5T-1: a triad with a coalesced pair at its centre, relating from inside each ring. Campbell's own layout."""
    a3, a4, a5 = ring
    spot = {a3: (-400.0, -5.0, 0.0), a4: (150.0, -314.0, 122.0), a5: (150.0, 311.0, -122.0)}
    for k, (x, y, turn) in spot.items():
        d.ring(x, y, k, turn)
    d.stack(0, 0, *pair, right=True, size=.72)
    images = {(a3, a4): (-145, -206, 64, 86, -26, (-22, -32)), (a4, a5): (184, 3, 88, 60, 0, (36, 0)), (a3, a5): (-152, 196, 64, 86, 26, (-14, 36))}
    for (p, q), (x, y, rx, ry, turn, at) in images.items():
        d.image(x, y, rx, ry, f'{p},{q}', turn, layer=1, at=at)
    # Points along each line, taken from his drawing, and where its arrowheads are.
    lines = {(a3, a4): (((-386, -42), (-44, -211), (18, -250), (112, -328)), (.17, .7, 1)),
             (a4, a3): (((89, -335), (28, -283), (-210, -140), (-344, -78), (-380, -68)), (.13, .95)),
             (a3, a5): (((-380, 40), (-266, 92), (-142, 147), (34, 264), (94, 313)), (.12, .86)),
             (a5, a3): (((112, 306), (-34, 189), (-83, 160), (-383, 17)), (.14, 1)),
             (a4, a5): (((165, -302), (148, -185), (140, -71), (141, 59), (167, 277)), (.24, 1)),
             (a5, a4): (((184, 261), (174, 189), (166, 92), (163, -13), (176, -262)), (.18, 1))}
    tags = {(a3, a4): (52, -241), (a4, a3): (-242, -146), (a3, a5): (-240, 116), (a5, a3): (-32, 178), (a4, a5): (118, -107), (a5, a4): (192, 95)}
    for r in a.relations:
        if r.kind == 'identity':
            pts, heads = lines[r.path]
            d.line(*pts, heads=heads, width=3, size=.8)
            d.tag(*tags[r.path], r.label)

    def dashed(back: bool, head_a: float, head_b: float, *pts: Point) -> None:
        d.line(*(pts[::-1] if back else pts), heads=(head_a, head_b), dash=True, color=SOFT, layer=0, width=2.6, size=.7)
    # From the pair round into each ring and back: the outer line of every loop runs clockwise.
    for s in (-1, 1):
        up = s < 0
        dashed(up, .3, 1, (10, s * 96), (6, s * 230), (-2, s * 330), (40, s * 420), (110, s * 440), (158, s * 416), (150, s * 390))
        dashed(up, .4, 1, (166, s * 392), (172, s * 430), (116, s * 462), (30, s * 440), (-22, s * 340), (-12, s * 230), (-8, s * 94))
        dashed(not up, .3, .8, (40, s * 96), (90, s * 146), (190, s * 172), (270, s * 230), (290, s * 300), (270, s * 372), (232, s * 376), (214, s * 352))
        dashed(not up, .3, 1, (206, s * 366), (236, s * 394), (284, s * 384), (314, s * 316), (296, s * 224), (206, s * 154), (110, s * 126), (56, s * 94))
        dashed(up, .3, .8, (-26, s * 94), (-70, s * 86), (-180, s * 60), (-270, s * 78), (-370, s * 132), (-470, s * 142), (-506, s * 86), (-490, s * 40), (-460, s * 32))
        dashed(up, .3, 1, (-460, s * 52), (-494, s * 74), (-486, s * 118), (-420, s * 120), (-320, s * 78), (-230, s * 40), (-150, s * 52), (-90, s * 92), (-40, s * 100))


def draw_image_triad(d: Drawing, a: Analysis, held: Centre, free: List[int]) -> None:
    """5T1-4: a coalesced pair behind one ring of a triad, with the image between that ring and the other two."""
    p, q = sorted(c.n for c in held.inside)
    top = next(r.path[-1] for r in a.relations if r.kind == 'whole' and r.path[0] == p)
    low = next(k for k in free if k != top)
    d.stack(-420, 0, p, q)
    place = {held.n: (-170.0, 0.0, 0.0), top: (190.0, -190.0, 128.0), low: (190.0, 190.0, -128.0)}
    for k, (x, y, turn) in place.items():
        d.ring(x, y, k, turn)
    d.image(-22, 0, 40, 160)
    d.line((-22, -216), (-22, -164), size=.6, width=2.4)
    d.text(-14, -234, 'Virtual Image?', 21)            # the draft's guess, not Campbell's
    for s, k in ((-1, top), (1, low)):
        for i, (o, dash) in enumerate(((-15, False), (0, True), (15, False))):
            one = [(-150, s * 18 + o * .4), (0, s * (40) + o), (160, s * 176 + o)]
            d.line(*(one if i != 2 else one[::-1]), heads=(.86,), size=.75, width=2.8, dash=dash)
        for far, c in ((250, SOFT), (268, INK)):
            seg = ((-204, s * 96), (-190, s * far * 1.25), (60, s * far * 1.42), (214, s * 236))
            d.line(*[bezier(seg, i / 10) for i in range(11)], heads=(), width=2.6, color=c, layer=0)
        r = next(r for r in a.relations if r.kind == 'whole' and r.path[-1] == k)
        seg = ((232, s * 244), (160, s * 440), (-440, s * 520), (-424, s * 128))
        d.line(*[bezier(seg, i / 14) for i in range(15)], heads=(.6,), dash=True, layer=0)
        d.tag(*bezier(seg, .42), r.label)
        d.line((-408, s * 126), (-380, s * 176), (-320, s * 160), (-284, s * 96), (-236, s * 40), heads=(.6,), dash=True, layer=0)
        d.level(-520, s * 146, '0')
        d.level(286, s * 266, '0')
    for o in (-9, 9):
        d.line(*((192 + o, -150), (150 + o * 1.4, 0), (192 + o, 150))[::1 if o < 0 else -1], heads=(.86,), size=.75, width=2.8)
        seg = ((258, -200 + o), (400 + o, -120), (400 + o, 120), (258, 200 - o))
        d.line(*[bezier(seg, i / 10) for i in range(11)], heads=(), width=2.6, color=SOFT if o < 0 else INK, layer=0)
    for out, up in ((210, False), (192, True)):
        pts = [(-434, -124), (-480, -178), (-420 - out * .62, -170), (-420 - out + 8, -90), (-420 - out, 0)]
        pts += [(x, -y) for x, y in pts[-2::-1]]
        d.line(*(pts[::-1] if up else pts), heads=(.55,), dash=True, color=SOFT if up else INK, layer=0)
    d.level(-564, 0, '1')
    d.level(86, 0, 'D')


def draw_triad_row(d: Drawing, a: Analysis, inner: Sequence[Centre], wall: int, facing: int) -> None:
    """5T1-6: a triad inside a wall that faces another centre."""
    name = paths(a)
    by = {c.n: c for c in inner}
    ks = sorted(by)
    where = {ks[-1]: 180.0, ks[0]: -60.0, ks[1]: 60.0}
    t = Triad(d, by, where)
    x0 = 336.0
    d.plate(x0, -H / 2, wall, 'r')
    x1 = x0 + W + GAP
    d.plate(x1, -H / 2, facing, 'l')
    h0, h1, end = x0 + .49 * W, x1 + .51 * W, x1 + W
    into = next(r for r in a.relations if r.path[0] == facing)
    for k, y in ((ks[-1], 0.0), (ks[0], -26.0), (ks[1], 26.0)):
        m = t.mouth(k)
        if y == 0:
            d.line(m, (x0, 0), heads=(), layer=3)
        else:
            corner(d, m, y, x0)
        d.line((h0 - 24, y), (h1 + 22, y), size=.9)
    y = -52.0
    m = t.mouth(into.path[-1])
    d.line((h1 + 22, y), (h0 - 24, y), size=.9)
    d.line((x0, y), (m[0] + 120, y), (m[0] + 58, y - 14), (m[0] + 32, m[1] + 22), heads=(1,), layer=4, size=.8)
    # Return parts, outside.
    b0, b1, b2 = (t.back[k] for k in (ks[0], ks[1], ks[-1]))
    d.line((end, -26), (end + 70, -70), (end + 50, -230), (330, -286), (b0[0] + 40, -270), b0, heads=(.55,), color=SOFT, layer=0)
    d.tag(end - 60, -266, name[(ks[0], wall, facing)])
    d.line(b0, (b0[0] + 6, -300), (240, -346), (end - 20, -326), (end + 122, -200), (end + 96, -70), (end + 2, -52), heads=(.4, 1), layer=0)
    d.tag(end + 74, -276, into.label)
    d.line((end, 26), (end + 70, 70), (end + 50, 230), (330, 286), (b1[0] + 40, 270), b1, heads=(.55,), color=SOFT, layer=0)
    d.tag(end - 60, 266, name[(ks[1], wall, facing)])
    d.line((end, 0), (end + 116, 60), (end + 100, 250), (300, 356), (-80, 372), (-330, 250), (-346, 60), b2, heads=(.5,), layer=0)
    d.tag(-60, 374, name[(ks[-1], wall, facing)])
    ring_levels(d, t)
    d.level(x0 - 8, H / 2 + 20, '1')
    d.level((x0 + W + x1) / 2, H / 2 + 18, 'D')
    d.level(end + 40, 96, '0')


def draw_row_facing(d: Drawing, a: Analysis, left: List[int], right: List[int], wall: int, facing: int) -> None:
    """5T1-8: Term 8 inside a wall that faces another centre."""
    name = paths(a)
    row = Row(d, left, right, gap=124)
    there, back = tuple(left + right[::-1]), tuple(right + left[::-1])
    row.through(there, YC - 40)
    row.through(back, YC + 40)
    row.over(YC - 40, name[there], up=True)
    row.over(YC + 40, name[back], up=False, head_x=(row.gap0 + row.gap1) / 2 - 172)
    mid, y0 = (row.gap0 + row.gap1) / 2, H + 46.0
    y1 = y0 + 132 + 16
    d.floor(mid, y0, wall, 'd')
    d.floor(mid, y1, facing, 'u')
    base = y1 + 132
    r = 26
    flows = [(left, YC - 6, 'l', mid - 20, True), (right, YC - 16, 'r', mid + 6, True), (right, YC + 14, 'r', mid + 34, False)]
    for seq, y, side, x, down in flows:
        s = 1 if side == 'l' else -1
        row.through(seq, y, head=False)
        h = row.hole(seq[-1]) - s * 24
        d.line((h, y), (x - s * r, y), heads=()) if down else d.line((x - s * r, y), (h, y), heads=(1,), size=.9)
        d.add(f'<path d="M{n(x - s * r)},{n(y)} Q{n(x)},{n(y)} {n(x)},{n(y + r)} V{n(y0)}" fill="none" stroke="#000" stroke-width="3.4"/>', 4)
        if down:
            d.line((x, y0 + 44), (x, y1 + 84), size=.9)
        else:
            d.line((x, y1 + 84), (x, y0 + 44), size=.9)
    end = row.end
    d.line((mid - 24, base), (mid - 40, base + 56), (mid - 220, base + 40), (-120, base - 130), (-142, YC + 90), (-60, YC), (0, YC - 6), heads=(.72,), color=SOFT, layer=0)
    d.tag(-96, base - 84, name[(*left, wall, facing)])
    d.line((mid + 14, base), (mid + 30, base + 48), (mid + 170, base + 26), (end + 96, base - 140), (end + 118, YC + 70), (end + 52, YC - 12), (end, YC - 16), heads=(.7,), color=SOFT, layer=0)
    d.tag(end + 74, base - 104, name[(*right, wall, facing)])
    into = next(r for r in a.relations if r.path[0] == facing)
    d.line((end, YC + 14), (end + 100, YC + 10), (end + 186, YC + 110), (end + 160, base - 90), (mid + 210, base + 84), (mid + 50, base + 82), (mid + 36, base + 2), heads=(.3, 1), layer=0)
    d.tag(end + 180, base - 160, into.label)
    row.levels(enclosed=True)
    d.level(mid - 172, y0 + 148, 'D')
    d.level(mid + 98, base + 22, '0')


def active(term: Term, lead: int = 1) -> Drawing:
    """Chooses the layout from what shares each space."""
    if sum(1 for _ in centres(term)) == 6:
        import term_diagrams6
        return term_diagrams6.active(term, lead)
    d, a = Drawing(), analyse(term, lead)
    around: List[int] = []
    core = term
    while len(core) == 1 and core[0].inside:
        around.append(core[0].n)
        core = core[0].inside
    out = around[::-1]                                   # innermost of the surrounding centres first

    def line(c: Centre) -> List[int]:
        return [k.n for k in chain_of(c)][::-1]
    if len(core) == 1:
        draw_chain(d, [core[0].n] + out)
    elif len(core) == 2 and all(not c.inside for c in core):
        pair = sorted(c.n for c in core)
        draw_stack_chain(d, a, pair, out) if out else draw_pairs(d, a, [tuple(pair)], [])
    elif len(core) == 2:
        def turn(c: Centre) -> int:
            return len(chain_of(c)[-1].inside)
        x, y = sorted(core, key=lambda c: (-turn(c), -len(chain_of(c)), -max(k.n for k in walk(c))))
        deep = chain_of(x)[-1]
        if turn(x) == 0:
            draw_row(d, a, line(x), line(y), out)
        elif turn(x) == 3 and not out:
            draw_triad_row(d, a, deep.inside, deep.n, y.n)
        elif all(not c.inside for c in deep.inside):
            draw_stack_row(d, a, sorted(c.n for c in deep.inside), line(x), line(y), out)
        else:
            p, q = sorted(deep.inside, key=lambda c: -len(chain_of(c)))
            draw_row_facing(d, a, line(p), line(q), deep.n, y.n)
    elif len(core) == 3:
        held = [c for c in core if c.inside]
        if a.images:
            draw_image_triad(d, a, held[0], [c.n for c in core if not c.inside])
        else:
            draw_triad(d, a, core, out)
    elif len(core) == 4:
        ks = sorted(c.n for c in core)
        held = [c for c in core if c.inside]
        if held:
            other = next(k for k in ks if k not in (1, 2, held[0].n))
            draw_two_pairs_apart(d, a, held[0], other, (lead, 3 - lead))
        else:
            draw_pairs(d, a, [(3 - lead, lead), (ks[2], ks[3])], out)
    else:
        ks = sorted(c.n for c in core)
        draw_five(d, a, (lead, 3 - lead), (ks[2], ks[3], ks[4]))
    return d


# --- a whole figure -------------------------------------------------------------

def figure(term: Term, title: str = '', lead: int = 1, bare: bool = False) -> str:
    """Title, passive view on the left and active view on the right, as Campbell sets them."""
    act = active(term, lead)
    x0, y0, x1, y1 = act.box
    pad, seen = 26.0, 300.0
    head = 56.0 if title else 0.0
    high = max(y1 - y0, seen)
    width = pad * 2 + seen + 46 + (x1 - x0)
    size = 27.0
    if title:
        size = min(27.0, (width - 2 * pad) / (len(title) * .56))
    height = high + head + 2 * pad
    mid = head + pad + high / 2
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(width)} {n(height)}" role="img">',
             f'<title>{title or write(term)}</title>', DEFS]
    if not bare:
        parts.append('<rect width="100%" height="100%" fill="#fff"/>')
    if title:
        parts.append(f'<text x="{n(width / 2)}" y="38" text-anchor="middle" font-size="{n(size)}" {FONT}>{title}</text>')
    parts.append(f'<g transform="translate({n(pad + seen / 2)} {n(mid)})">{passive(term).body()}</g>')
    parts.append(f'<g transform="translate({n(pad + seen + 46 - x0)} {n(mid - (y0 + y1) / 2)})">{act.body()}</g>')
    return '\n'.join(parts + ['</svg>']) + '\n'


def main() -> None:
    if len(sys.argv) > 1:
        for text in sys.argv[1:]:
            sys.stdout.write(figure(parse(text)))
        return
    from torch_nnn import system5_terms, system6_terms
    for system, terms in ((5, system5_terms), (6, system6_terms)):
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'figures', f'system{system}')
        os.makedirs(folder, exist_ok=True)
        for e in terms.ENTRIES:
            with open(os.path.join(folder, f'{e.code}.svg'), 'w') as f:
                f.write(figure(e.term, f'{e.code} {e.name}'))


if __name__ == '__main__':
    main()

