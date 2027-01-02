#!/usr/bin/env python3
"""
Draws docs/figures/apl-world.svg from torch_nnn/apl_world.py: the picture of the city inside the world,
with the terms of Alexander's 253 patterns in colour and the 466 others pale.

    python3 tools/apl_world_figure.py
"""

from collections import Counter

from city_figure import Paint, picture
from ngram_figures import ROOT

from torch_nnn.algebra import kind
from torch_nnn.apl import CATEGORIES, title
from torch_nnn.apl_world import division, left, seats
from torch_nnn.archetypes import name
from torch_nnn.city import CITY, twins
from torch_nnn.polygraph import called, partition

COLOUR = {'Towns': '#6a4ce2', 'Buildings': '#00a888', 'Construction': '#f47230'}
PALE, LIT = ('#8a8a8a', .1), .62


def figure() -> str:
    has = {m: p for p, m in seats().items()}
    kinds = Counter(map(kind, has))

    def ground(m: int) -> tuple:
        return (COLOUR[division(has[m])], LIT) if m in has else PALE

    def said(m: int) -> str:
        return f'{called(m).code} {name(m)}: ' + (f'{has[m]} {title(has[m])}' if m in has else 'no pattern')

    def paint(m: int) -> Paint:
        if sum(partition(m)) > CITY:
            return said(m), [ground(m)], 1 if m in has else .38
        both = twins(m)
        taken = [x for x in both if x in has]
        return f'{called(m).code}: ' + '; '.join(said(x) for x in both), [ground(x) for x in both], 1 if taken else .38

    return picture("Alexander's patterns in the world", f'Each of the {len(has)} patterns has a term of its own. The {len(left())} pale squares are left over.',
                   [(f"{kinds['closed']} patterns", 'one more centre round each'), ('The city', 'left half: round it. Right half: beside it.'),
                    (f"{kinds['open']} patterns", 'one more centre beside each'), (f"{kinds['bridge']} patterns", 'among the 147 bridges')], paint,
                   [(*PALE, 'no pattern')],
                   [(COLOUR[c], LIT, f'{c}: {r[0]} to {r[-1]}') for c, r in CATEGORIES.items()])


def main() -> None:
    path = ROOT / 'docs' / 'figures' / 'apl-world.svg'
    path.write_text(figure(), encoding='utf-8')
    print(path.relative_to(ROOT))


if __name__ == '__main__':
    main()
