"""
Turning a circle inside out.

    python3 -m torch_nnn.flips          # the groups of Systems 1 to 8, and Campbell's transpositions
    python3 -m torch_nnn.flips --page   # docs/FLIPS.md

Draw a term as circles and put the drawing on a sphere. Nothing on a sphere is outside: that is
only the region the viewer has chosen to stand in. Step across one circle and the drawing turns
inside out there. What the circle held comes out, and everything else goes in.

In Matula numbers, a circle holding a beside the rest b is the factor p(a) of m = p(a) * b, and

    flip:  p(a) * b  ->  a * p(b)

Flipping back returns the same number. The terms that flips can reach from one another are the
rootings of one free tree, which is why there are 48 terms in System 6 and 11 groups of them.
The argument is in docs/FLIPS.md.

Campbell calls the move a perceptual transposition. `turn` does it to a numbered centre, so the
transpositions he describes can be checked against it.
"""

import sys
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
from typing import Dict, FrozenSet, Iterator, List, NamedTuple, Set, Tuple

from .interfaces import Centre, Term, centres, parse, relabel
from .matula import enumerate_matula_trees, nth_prime, prime_factorization, prime_index
from .system5_terms import SYSTEM_4

# --- on numbers -------------------------------------------------------------------------------


def flip(m: int, p: int) -> int:
    """Turn the circle that is the prime factor p of m inside out."""
    if m % p:
        raise ValueError(f'{p} does not divide {m}')
    return prime_index(p) * nth_prime(m // p)


def flips(m: int) -> Dict[int, int]:
    """Every flip of m, by the prime it turns."""
    return {p: flip(m, p) for p, _ in prime_factorization(m)} if m > 1 else {}


def group(m: int) -> List[int]:
    """Everything that flips can reach from m, m first."""
    found = [m]
    for x in found:
        found += [y for y in dict.fromkeys(flips(x).values()) if y not in found]
    return found


def terms(n: int) -> List[int]:
    """The terms of System n. The root of each tree is the outside, so a tree has n + 1 nodes."""
    return [t.matula for t in enumerate_matula_trees(n + 1)]


def groups(n: int) -> List[List[int]]:
    """The terms of System n, gathered into the groups that flips make."""
    found: List[List[int]] = []
    seen: Set[int] = set()
    for m in terms(n):
        if m not in seen:
            found.append(group(m))
            seen.update(found[-1])
    return found


def moves(n: int) -> Set[FrozenSet[int]]:
    """The flips of System n that lead from one term to a different one, each counted once for both ways."""
    return {frozenset((m, x)) for m in terms(n) for x in flips(m).values() if x != m}


# --- on numbered centres ----------------------------------------------------------------------

def settled(term: Term) -> Term:
    """The same term with the centres that share a space put in order."""
    return tuple(sorted((Centre(c.n, settled(c.inside)) for c in term), key=lambda c: c.n))


def turn(term: Term, n: int) -> Term:
    """Turn centre n inside out. It must be one of the outermost centres."""
    inner = [c.inside for c in term if c.n == n]
    if not inner:
        raise ValueError(f'centre {n} is not outermost')
    return settled(inner[0] + (Centre(n, tuple(c for c in term if c.n != n)),))


Regions = Counter      # of frozensets: the centres that border each region


def regions(term: Term) -> Regions:
    """The regions the circles cut the sphere into, each as the set of circles round it. No flip changes this."""
    def visit(inside: Term, own: Tuple[int, ...]) -> Iterator[FrozenSet[int]]:
        yield frozenset(own + tuple(c.n for c in inside))
        for c in inside:
            yield from visit(c.inside, (c.n,))
    return Counter(visit(term, ()))


def without(found: Regions, n: int) -> Regions:
    """The regions left when circle n is rubbed out, joining the two on either side of it."""
    a, b = [r for r in found.elements() if n in r]
    left = found - Counter([a, b])
    left[(a | b) - {n}] += 1
    return left


def movers(before: Term, after: Term) -> List[Tuple[int, ...]]:
    """
    The fewest centres that have to be lifted out and put back elsewhere to get from one term to
    the other, everything else being flips. [()] means that flips alone are enough. When several
    choices of centre would do, all are given.
    """
    names = sorted(c.n for c in centres(before))
    for size in range(len(names) + 1):
        found = []
        for lifted in combinations(names, size):
            a, b = regions(before), regions(after)
            for n in lifted:
                a, b = without(a, n), without(b, n)
            if a == b:
                found.append(lifted)
        if found:
            return found
    raise ValueError('the terms have different centres')


# --- what Campbell says turns -----------------------------------------------------------------

class Transposition(NamedTuple):
    system: int
    change: str
    before: str
    after: str
    named: Tuple[int, ...]     # the centres he says are transposed, none if he does not say


FISHERMAN: List[Transposition] = [     # A Fisherman's Guide (1985)
    Transposition(2, 'objective to subjective', '((1)2)', '(1)(2)', (2,)),
    Transposition(3, 'Term 1 to Term 2', '(((1)2)3)', '((1)2)(3)', (3,)),
    Transposition(3, 'Term 3 to Term 4', '((2)(3)1)', '(1)(2)(3)', (1,)),
]


def _cycle() -> List[Transposition]:
    """The six steps of System 4's particular terms, and who turns according to the revised Fisherman's Guide."""
    order = [(1, 4, ()), (4, 2, (3,)), (2, 8, (2,)), (8, 5, (2,)), (5, 7, ()), (7, 1, (1, 2))]
    return [Transposition(4, f'T{a} to T{b}', SYSTEM_4[a], SYSTEM_4[b], named) for a, b, named in order]


CYCLE: List[Transposition] = _cycle()


PAIRS = [[(1,), (2,)], [(3,), (4,)]]      # he pairs centre 1 with 2 and centre 3 with 4


def paired(before: Term, after: Term) -> bool:
    """Whether a step is a flip, or moves one centre that can be either of a pair."""
    return movers(before, after) in ([()], *PAIRS)


def renumbered() -> Tuple[int, int]:
    """
    Number the centres of each of the six terms in any way at all. In how many of the 24^6 cases
    is every step of the cycle paired, as it is with his numbering?
    """
    drawn = [[relabel(parse(t.before), dict(enumerate(names, 1))) for names in permutations((1, 2, 3, 4))] for t in CYCLE]
    size = len(drawn[0])
    ways = [[int(i == j) for j in range(size)] for i in range(size)]
    for here, there in zip(drawn, drawn[1:] + drawn[:1]):
        step = [[paired(a, b) for b in there] for a in here]
        ways = [[sum(row[k] for k in range(size) if step[k][j]) for j in range(size)] for row in ways]
    return sum(ways[i][i] for i in range(size)), size ** len(CYCLE)


def reordered() -> Tuple[int, int]:
    """The same with his numbering, but the six terms in any order round the cycle."""
    first, *rest = [parse(t.before) for t in CYCLE]
    cycles = [[first, *order] for order in permutations(rest)]
    return sum(all(paired(a, b) for a, b in zip(c, c[1:] + c[:1])) for c in cycles), len(cycles)


def main() -> None:
    if '--page' in sys.argv:
        from .flips_page import page
        path = Path(__file__).resolve().parent.parent / 'docs' / 'FLIPS.md'
        path.write_text(page(), encoding='utf-8')
        print(path.name)
        return
    print('System  terms  flips  groups  sizes')
    for n in range(1, 9):
        found = groups(n)
        sizes = ' '.join(map(str, sorted(map(len, found), reverse=True)))
        print(f'{n:4}{len(terms(n)):8}{len(moves(n)):7}{len(found):8}  {sizes if n < 7 else ""}')
    for t in FISHERMAN + CYCLE:
        found = movers(parse(t.before), parse(t.after))
        does = f'flip of {t.named[0]}' if found == [()] else 'one centre moves: ' + ' or '.join(str(c) for c, in found)
        print(f"System {t.system}, {t.change:24} he names {' '.join(map(str, t.named)) or '-':4} {does}")


if __name__ == '__main__':
    main()
