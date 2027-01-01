"""
Circles that cross: the doors between the terms of one System.

    python3 -m torch_nnn.crossings            # how many there are
    python3 -m torch_nnn.crossings T4 T3      # the doors of a term, and how its pairs can cross
    python3 -m torch_nnn.crossings --page     # docs/CROSSINGS.md

In the polygraph one more circle is always put in one of the spaces of a term. Here it may also be
put on a wall, half in and half out. Push it in, and one term of the next System is there. Pull it
out, and it is another. So a wall is a door between two terms.

    spaces      n + 1 in a term of System n, and each makes a term of System n + 1
    walls       n, and each makes a door between two of those
    so          what grows from a term is joined up by its doors just as its spaces are by its walls

Two circles that cross have three regions: two sides, and what they share. There is a way out for
each region that is empty. With nothing shared they can come apart. With nothing in one side, that
circle can go into the other.

Campbell says of two centres that face each other and hold nothing that they are "coalesced as one,
but are two": they share one inside and one outside. He does not draw them as crossing circles. That
a coalesced pair is a crossing is a reading of this project.
"""

import sys
from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterator, List, NamedTuple, Optional, Tuple

from .flips import terms
from .interfaces import Centre, Term, facings, matula
from .matula import nth_prime, prime_factorization, prime_index
from .polygraph import LAST, called, inside, size

# --- doors --------------------------------------------------------------------------------------


@lru_cache(maxsize=None)
def walls(m: int) -> Dict[Tuple[int, int], int]:
    """One more circle on each wall of m: the term when it is pulled out, the term when it is pushed in, and how many walls are alike."""
    out: Dict[Tuple[int, int], int] = {}
    for p, v in prime_factorization(m) if m > 1 else []:
        k, rest = prime_index(p), m // p
        out[2 * m, rest * nth_prime(2 * k)] = v
        for (a, b), ways in walls(k).items():
            out[rest * nth_prime(a), rest * nth_prime(b)] = v * ways
    return out


@lru_cache(maxsize=None)
def shed(m: int) -> Tuple[int, ...]:
    """What is left of m when a circle with nothing in it is taken away."""
    out = set()
    for k in inside(m):
        rest = m // nth_prime(k)
        out |= {rest} if k == 1 else {rest * nth_prime(x) for x in shed(k)}
    return tuple(sorted(out))


def doors(m: int) -> List[Tuple[int, bool]]:
    """The terms one door away, and whether the circle goes in to make them. Otherwise it comes out."""
    found = [(b if m == a else a, m == a) for less in shed(m) for a, b in walls(less) if m in (a, b)]
    return sorted(found, key=lambda x: (x[1], x[0]))


@lru_cache(maxsize=None)
def depth(m: int) -> int:
    """In how many pairs of centres one is inside the other. Every door changes it by one."""
    return sum(size(k) - 1 + depth(k) for k in inside(m))


# --- the pairs that face each other ---------------------------------------------------------------

class Pair(NamedTuple):
    members: Tuple[int, int]        # by their numbers
    ways: int                       # in how many ways one of them can go into the other
    called: str
    leads: Tuple[int, ...]          # the terms that makes


def _moved(term: Term, owner: Optional[int], what: Centre, into: Centre, here: Optional[int] = None) -> Term:
    """The term when one centre goes into another beside it."""
    if here == owner:
        return tuple(Centre(c.n, (*c.inside, what)) if c is into else c for c in term if c is not what)
    return tuple(Centre(c.n, _moved(c.inside, owner, what, into, c.n)) for c in term)


def pairs(term: Term) -> List[Pair]:
    """The pairs that face each other by Campbell's rule, and what becomes of each if the two cross. Triads are left out."""
    out = []
    for f in facings(term):
        if len(f.members) == 2:
            a, b = f.members
            free = [(x, y) for x, y in ((a, b), (b, a)) if not x.inside]
            level = bool(a.inside and b.inside) and a.height == b.height
            out.append(Pair((a.n, b.n), len(free), 'partly coalesced' if level else f.kind,
                            tuple(sorted({matula(_moved(term, f.owner, x, y)) for x, y in free}))))
    return sorted(out)


# --- how many ways circles can cross --------------------------------------------------------------

# The shapes a cluster of two or three can have, after R. J. Mathar, arXiv:1603.00077: how many circles,
# how many shapes of this kind, and the cycles in which its symmetries move the regions inside.
CLUSTERS = (
    (2, 1, {(1, 1, 1): 1, (1, 2): 1}),
    (3, 2, {(1,) * 7: 1, (1, 1, 1, 2, 2): 3, (1, 3, 3): 2}),
    (3, 1, {(1,) * 5: 1, (1, 2, 2): 1}),
    (3, 2, {(1,) * 7: 1, (1,) * 5 + (2,): 1, (1, 1, 1, 2, 2): 1, (1, 2, 2, 2): 1}),
    (3, 1, {(1,) * 5: 1}))


@lru_cache(maxsize=None)
def arrangements(n: int, most: int) -> int:
    """The ways to arrange n circles that cross in clusters of at most so many. With 1 they are the terms."""
    if n == 0:
        return 1
    return sum(sum(d * _pieces(d, most) for d in range(1, k + 1) if k % d == 0) * arrangements(n - k, most) for k in range(1, n + 1)) // n


@lru_cache(maxsize=None)
def _pieces(n: int, most: int) -> int:
    """Those in one piece: a circle round anything, or a cluster with anything in its regions."""
    return arrangements(n - 1, most) + sum(shapes * _fillings(n - k, most, cycles) for k, shapes, cycles in CLUSTERS if k <= min(n, most))


def _fillings(n: int, most: int, cycles: Dict[Tuple[int, ...], int]) -> int:
    """The ways to put n circles into the regions of a cluster, by Polya's theorem."""
    total = 0
    for lengths, times in cycles.items():
        row = [1] + [0] * n
        for j in lengths:
            row = [sum(arrangements(i, most) * row[k - i * j] for i in range(k // j + 1)) for k in range(n + 1)]
        total += times * row[n]
    return total // sum(cycles.values())


@lru_cache(maxsize=None)
def one_pair(n: int) -> int:
    """Those in which just two circles cross."""
    return sum((one_pair(k - 1) + _fillings(k - 2, 1, CLUSTERS[0][2])) * arrangements(n - k, 1) for k in range(2, n + 1))


# --- the command ------------------------------------------------------------------------------

def find(code: str) -> Iterator[str]:
    m = next((m for n in range(1, LAST + 1) for m in terms(n) if called(m).code == code), None)
    if m is None:
        sys.exit(f'{code} is not the code of a term')
    yield f'{code} {called(m).name}: {depth(m)} pairs nested'
    for x, goes_in in doors(m):
        yield f'  a circle {"goes in " if goes_in else "comes out"}  {called(x).code:19} {called(x).name}'
    for p in pairs(called(m).term):
        ways = {0: 'can only come apart', 1: 'one way in', 2: 'either can go in'}[p.ways]
        yield f"  {p.members[0]} and {p.members[1]} {p.called}: {ways}{', to ' + called(p.leads[0]).code if p.leads else ''}"


def main() -> None:
    args = sys.argv[1:]
    if args == ['--page']:
        from .crossings_page import page
        path = Path(__file__).resolve().parent.parent / 'docs' / 'CROSSINGS.md'
        path.write_text(page(), encoding='utf-8')
        print(path.name)
        return
    if args:
        for code in args:
            print('\n'.join(find(code)))
        return
    print('System   terms   doors  one pair crosses  any pairs  clusters of three too')
    for n in range(1, LAST + 1):
        print(f'{n:6}{arrangements(n, 1):8}{sum(len(walls(m)) for m in terms(n - 1)) if n > 1 else 0:8}{one_pair(n):18}{arrangements(n, 2):11}{arrangements(n, 3):23}')


if __name__ == '__main__':
    main()
