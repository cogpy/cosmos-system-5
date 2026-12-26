#!/usr/bin/env python3
"""
Draws docs/figures/term-faces.svg from torch_nnn/faces.py: the nine terms of System 4 on tetrahedra.

    python3 tools/faces_figure.py
"""

from itertools import combinations

from ngram_figures import GREY, INK, Drawing

from torch_nnn.faces import TERMS, held, signature
from torch_nnn.interfaces import NAMES

# The four corners seen so that faces 1 2 3 and 2 3 4 are both turned to the viewer
SPOT = {1: (-1.0, 0.12), 2: (-0.12, -0.92), 3: (0.1, 0.86), 4: (1.0, -0.06)}
COLOUR = {1: '#257de0', 2: '#e8602c', 3: '#00a383', 4: '#8a2f7a'}      # told apart in all common colour blindness
OUTLINE = (1, 2, 4, 3)
SIZE, WIDE, HIGH, LEFT, TOP = 104, 384, 330, 24, 150
KINDS = ('vertex', 'edge', 'face', 'cell')


def main() -> None:
    d = Drawing(TOP + 3 * HIGH + 10)
    d.text(40, 44, 'The nine terms of System 4: which face of the tetrahedron each centre holds', 24, INK, 600, 'start')
    d.text(40, 72, 'A centre holds itself and everything inside it. What it holds is drawn in its colour. '
           'A filled corner is a centre that holds only itself.', 15, anchor='start')
    for n, colour in COLOUR.items():
        x = 48 + (n - 1) * 150
        d.dot((x, 104), 9, colour)
        d.text(x + 18, 109, f'{n}  {NAMES[4][n]}', 14, INK, anchor='start')
    for i, k in enumerate(range(9, 0, -1)):
        term, name = TERMS[f'T{k}']
        cx, cy = LEFT + (i % 3 + 0.5) * WIDE, TOP + (i // 3) * HIGH + 122
        at = {n: (cx + x * SIZE, cy + y * SIZE) for n, (x, y) in SPOT.items()}
        faces = held(term)
        for n, f in sorted(faces.items(), key=lambda item: -len(item[1])):
            if len(f) == 4:
                d.shape([at[c] for c in OUTLINE], COLOUR[n], 3.4, COLOUR[n], 0.13)
            elif len(f) == 3:
                mx, my = (sum(at[c][j] for c in f) / 3 for j in (0, 1))
                inner = [(mx + (at[c][0] - mx) * 0.9, my + (at[c][1] - my) * 0.9) for c in sorted(f)]
                d.shape(inner, COLOUR[n], 2.6, COLOUR[n], 0.2)
        for a, b in combinations(SPOT, 2):
            hidden = (a, b) == (1, 4)
            dash = ' stroke-dasharray="4 5"' if hidden else ''
            d.parts.append(f'<line x1="{at[a][0]:.1f}" y1="{at[a][1]:.1f}" x2="{at[b][0]:.1f}" y2="{at[b][1]:.1f}" '
                           f'stroke="#b5b5b5" stroke-width="1.1"{dash}/>')
        for n, f in faces.items():
            if len(f) == 2:
                a, b = sorted(f)
                d.line(at[a], at[b], COLOUR[n], 7)
        for n in SPOT:
            only = len(faces[n]) == 1
            d.dot(at[n], 14, COLOUR[n] if only else '#fff', COLOUR[n], 2.4)
            d.text(at[n][0], at[n][1] + 5, n, 14, '#fff' if only else COLOUR[n], 700)
        d.text(cx, cy + 128, f'T{k}  {name}', 16, INK, 600)
        d.text(cx, cy + 149, ' · '.join(f'{c} {w if c == 1 else {"vertex": "vertices"}.get(w, w + "s")}'
                                        for c, w in zip(signature(term), KINDS) if c), 13.5, GREY)
    d.save('term-faces.svg')


if __name__ == '__main__':
    main()
