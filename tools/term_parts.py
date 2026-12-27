"""
The parts a term is drawn with, in Campbell's style: plates, rings, white arrows, flow lines, labels.

There is one flat interface. It is 260 long at the near edge and 130 deep, with an opening of 54 by
148, and is only ever turned, never stretched. A closed surface has the same opening. Campbell
himself drew them at different sizes from one page to the next, which made some look heavier than
others when the drawings stood side by side. Shapes and shading are measured from Figures 29 to 41
of Fisherman's Guide and from his System 5 drawings.
"""

import math
from typing import Dict, List, Optional, Sequence, Tuple

Point = Tuple[float, float]

# --- the look -------------------------------------------------------------------

W, H, TAPER = 130.0, 260.0, 31.0          # a plate: width, height at the near edge, how much the far edge loses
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
        self.images: List[Point] = []
        self.words: List[Tuple[float, float, float, float, str]] = []      # the room each letter takes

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
        self.words.append((x - half, y - size * .4, x + half, y + size * .45, s + sub))
        self.reach((x - half, y - size * .6), (x + half, y + size * .6))

    def level(self, x: float, y: float, sub: str) -> None:
        if sub == 'D':
            self.text(x, y, 'D', 38)
        else:
            self.text(x, y, 'L', 36, sub)

    def number(self, x: float, y: float, k: int) -> None:
        rx, size = (19.5, 35) if k < 10 else (24, 32)
        self.add(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="27" fill="#fff" stroke="#000" stroke-width="1.6"/>'
                 f'<text x="{n(x)}" y="{n(y + 12.5)}" text-anchor="middle" font-size="{size}" {FONT}>{k}</text>', 5)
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

    def ring(self, x: float, y: float, k: int, angle: float) -> None:
        """A closed surface: an egg with its opening turned to `angle` (degrees, clockwise, 0 is right)."""
        a, b = 63.0, 107.0
        self.add(f'<g transform="translate({n(x)} {n(y)}) rotate({n(angle)})">'
                 f'<ellipse rx="63" ry="107" fill="url(#ring)"/>'
                 f'<ellipse cx="17" rx="50" ry="99" fill="url(#rim)" clip-path="url(#egg)"/>'
                 f'<ellipse cx="21" rx="27" ry="74" fill="url(#holeR)" stroke="#000" stroke-width="1.4"/>'
                 f'<ellipse rx="63" ry="107" fill="none" stroke="#000" stroke-width="1.6"/></g>', 3)
        self.reach((x - b, y - b), (x + b, y + b))
        t = math.radians(angle)
        # The number sits on the closed side, toward the lower or outer end.
        lx, ly = -a * .42, b * .5 * (1 if math.cos(t) >= -.01 else -1)
        self.number(x + lx * math.cos(t) - ly * math.sin(t), y + lx * math.sin(t) + ly * math.cos(t), k)

    def image(self, x: float, y: float, rx: float, ry: float, label: str = '', turn: float = 0, layer: int = 2, at: Point = (0, 0)) -> None:
        self.images.append((x, y))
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
