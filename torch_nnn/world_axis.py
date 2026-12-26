"""
Terms read as forms of the world axis, by the motifs of M. A. van der Sluijs.

    python3 -m torch_nnn.world_axis                   # the motifs, and how many System 9 terms show each
    python3 -m torch_nnn.world_axis 9T9-1-1-1-1-1     # what one term shows (Systems 4 to 9)
    python3 -m torch_nnn.world_axis 257               # the System 9 terms that show one motif
    python3 -m torch_nnn.world_axis --page            # docs/WORLD_AXIS.md

"Traditional Cosmology" numbers 466 motifs from creation myths, most of them about a column that
joins the earth and the sky. A term is a rooted tree, so it can be read as such a column:

    the ground    what is outside everything
    a column      an outermost centre, with all that is inside it
    a summit      an innermost centre
    a layer       one centre inside another

Up is inward here. That is a choice, made because Campbell puts light in the innermost centres.

Only motifs about the shape of the column can be read off a term, and those are few. The others
say what is on the column, what travels along it, or what becomes of it.
"""

import sys
from functools import lru_cache
from math import prod
from pathlib import Path
from typing import Callable, Dict, List, NamedTuple, Tuple

from .faces import CODES
from .interfaces import matula
from .matula import nth_prime, prime_factorization, prime_index
from .system9_terms import ENTRIES


# --- a term as a tree on the ground, by its Matula number -------------------------------------

@lru_cache(None)
def branches(m: int) -> Tuple[int, ...]:
    """What is directly inside, each as the number of its own contents."""
    return tuple(prime_index(p) for p, times in (prime_factorization(m) if m > 1 else []) for _ in range(times))


@lru_cache(None)
def layers(m: int) -> int:
    return 1 + max(map(layers, branches(m))) if m > 1 else 0


@lru_cache(None)
def every(m: int) -> Tuple[int, ...]:
    """The contents of every centre of the term, as numbers."""
    out: List[int] = []
    for inside in branches(m):
        out += [inside, *every(inside)]
    return tuple(out)


def hold(*inside: int) -> int:
    """Centres side by side, each given by its contents."""
    return prod(nth_prime(m) for m in inside)


def upside_down(m: int) -> List[int]:
    """
    A single column turned over, once for each summit that can go into the ground.

    The summit becomes the ground and the ground a summit. With more than one column the ground
    is not an end of the tree, so this is only for closed terms.
    """
    if len(branches(m)) != 1:
        raise ValueError('only a single column can be turned upside down')
    out = set()

    def climb(inside: int, below: int) -> None:
        held = branches(inside)
        if not held:
            out.add(nth_prime(below))
        for i, b in enumerate(held):
            climb(b, hold(*held[:i], *held[i + 1:], below))
    climb(branches(m)[0], 1)
    return sorted(out)


# --- the motifs -------------------------------------------------------------------------------

class Motif(NamedTuple):
    number: int
    title: str                  # his, shortened
    shape: str                  # what is looked for
    shows: Callable[[int], bool]


SUMMIT = 1                      # a centre with nothing in it

MOTIFS: List[Motif] = [
    Motif(65, 'the solitary column', 'one column that never forks', lambda m: len(branches(m)) == 1 and all(len(branches(c)) < 2 for c in every(m))),
    Motif(221, 'four trees, pillars or mountains', 'four columns', lambda m: len(branches(m)) == 4),
    Motif(224, 'four roots, branches or sides surrounding the column', 'a centre that holds four', lambda m: any(len(branches(c)) == 4 for c in every(m))),
    Motif(244, 'eight cardinal directions', 'eight columns', lambda m: len(branches(m)) == 8),
    Motif(246, 'seven or nine sectors of horizontal space', 'seven or nine columns', lambda m: len(branches(m)) in (7, 9)),
    Motif(249, 'bifurcation of the summit', 'a centre that holds two summits and nothing else', lambda m: any(branches(c) == (SUMMIT,) * 2 for c in every(m))),
    Motif(257, 'three extensions at the summit', 'a centre that holds three summits and nothing else', lambda m: any(branches(c) == (SUMMIT,) * 3 for c in every(m))),
    Motif(260, 'bifurcation of the extensions of the column', 'a fork above a fork',
          lambda m: any(len(branches(c)) > 1 and any(len(branches(d)) > 1 for d in every(c)) for c in every(m))),
    Motif(261, 'bifurcation of the bottom of the column', 'a column whose lowest centre holds two, not both summits',
          lambda m: any(len(branches(c)) == 2 and branches(c) != (SUMMIT,) * 2 for c in branches(m))),
    Motif(264, 'two juxtaposed columns', 'two columns', lambda m: len(branches(m)) == 2),
    Motif(266, 'three juxtaposed columns', 'three columns', lambda m: len(branches(m)) == 3),
]
BY_NUMBER: Dict[int, Motif] = {x.number: x for x in MOTIFS}


def shown(m: int) -> List[int]:
    """The numbers of the motifs a term shows."""
    return [x.number for x in MOTIFS if x.shows(m)]


def label(m: int) -> str:
    """The motifs a term shows, for a table."""
    return ', '.join(map(str, shown(m))) or '–'


def main() -> None:
    args = sys.argv[1:]
    if args == ['--page']:
        from .world_axis_page import page
        path = Path(__file__).resolve().parent.parent / 'docs' / 'WORLD_AXIS.md'
        path.write_text(page(), encoding='utf-8')
        print(path.name)
        return
    if not args:
        for x in MOTIFS:
            print(f'{x.number:4} {x.title:55} {sum(x.shows(matula(e.term)) for e in ENTRIES):4}  {x.shape}')
        return
    numbers = {code: m for m, code in CODES.items() if not code.startswith('S3')}
    for word in args:
        if word.isdigit() and int(word) in BY_NUMBER:
            x = BY_NUMBER[int(word)]
            print(f'{x.number} {x.title}: ' + ', '.join(e.code for e in ENTRIES if x.shows(matula(e.term))))
        elif word in numbers:
            m = numbers[word]
            print(f'{word}: {len(branches(m))} column(s), {layers(m)} layer(s)')
            for k in shown(m):
                print(f'  {k} {BY_NUMBER[k].title}')
            if len(branches(m)) == 1:
                print('  upside down: ' + ', '.join(CODES[x] for x in upside_down(m)))
        else:
            sys.exit(f'{word} is neither the code of a term nor the number of a motif used here')


if __name__ == '__main__':
    main()
