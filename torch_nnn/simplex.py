"""
System n on its simplex: n centres are the n corners of an (n-1)-simplex.

System 2 is a line, 3 a triangle, 4 a tetrahedron, 5 a pentachoron. A term splits
the corners into groups, and each group is a smaller simplex split again, so a
rooted tree is simplices nested in simplices. The top split already gives the kind:

    closed   no split: all n corners in one group
    open     some corner stands alone
    bridge   two or more groups, none of them a single corner

A bridge is therefore a splitting into opposite faces. In System 4 the only one is
2 + 2, a pair of opposite edges.

System 4 exactly
----------------
The six particular terms 1 2 4 5 7 8 are the units mod 9, and they are the six
edges of the tetrahedron:

    di-mension    {u, -u}       opposite edges               3 of them
    tri-mension   pqr = +1      three edges at one corner    4
                  pqr = -1      three edges round one face   4

Campbell's 1/7 cycle 1 4 2 8 5 7 turns this figure about one axis, whose ends are
his Form {1, 2, 5} (a corner) and Emptiness {4, 7, 8} (the face opposite).

Which tree each numbered term is comes from his figures, see TERMS. That is a
separate labelling: the four corners here are not his centres 1 to 4.

The dual tetrahedron swaps corners with faces, so calling +1 the corners is a
choice. Everything else follows from multiplication mod 9.
"""

from itertools import combinations, permutations
from math import comb
from typing import Dict, FrozenSet, Iterator, List, Sequence, Tuple

from .algebra import UNITS, heatmap

Face = FrozenSet[int]
Split = Tuple[int, ...]


# --- any system -----------------------------------------------------------------

def faces(n: int, corners: int) -> List[Face]:
    """The faces of System n's simplex with this many corners (2 = edges)."""
    return [frozenset(c) for c in combinations(range(n), corners)]


def opposite(n: int, face: Face) -> Face:
    """The face on all the other corners."""
    return frozenset(range(n)) - face


def rotations(n: int) -> Iterator[Tuple[int, ...]]:
    """Even permutations of the corners: n!/2 of them, 12 for System 4, 60 for System 5."""
    for p in permutations(range(n)):
        if sum(p[i] > p[j] for i, j in combinations(range(n), 2)) % 2 == 0:
            yield p


def split_kind(split: Split) -> str:
    if len(split) == 1:
        return 'closed'
    return 'open' if 1 in split else 'bridge'


def splits(n: int, kind: str = '') -> Dict[Split, int]:
    """Ways to split n corners into groups, with how many terms lie over each."""
    return {s: terms for s, terms in heatmap(n).items() if kind in ('', split_kind(s))}


def ways(split: Split) -> int:
    """How many ways the corners themselves can be divided into groups of these sizes."""
    left, out = sum(split), 1
    for size in sorted(set(split)):
        same = split.count(size)
        for i in range(same):
            out = out * comb(left, size)
            left -= size
        for i in range(2, same + 1):
            out //= i
    return out


# --- System 4: the tetrahedron in Z/9 -------------------------------------------

DIMENSIONS: List[Face] = [frozenset((u, 9 - u)) for u in UNITS if u < 9 - u]


def tri_mensions() -> Dict[Face, int]:
    """Three terms whose product is +1 or -1 mod 9: exactly one end of each dimension."""
    signs = {1: 1, 8: -1}
    return {frozenset(t): signs[t[0] * t[1] * t[2] % 9]
            for t in combinations(UNITS, 3) if t[0] * t[1] * t[2] % 9 in signs}


CORNERS: List[Face] = sorted((t for t, sign in tri_mensions().items() if sign == 1), key=sorted)


# Matula number of each System 4 term, checked against the nesting diagrams in
# Fisherman's Guide, Figs. 34 to 46. Closed: 9 8 7 6. Open: 5 4 2 1. Bridge: 3.
TERMS: Dict[int, int] = {9: 11, 8: 13, 7: 17, 6: 19, 5: 10, 4: 14, 3: 9, 2: 12, 1: 16}

CYCLE: Dict[int, int] = {1: 4, 4: 2, 2: 8, 8: 5, 5: 7, 7: 1}  # 1/7 = 0.142857...


def stages(start: int = 8) -> Iterator[Tuple[int, int, int]]:
    """
    Where Campbell's three Particular sets stand at each of the 12 stages.

    They follow one cycle, four stages apart, so at every stage they fill a whole
    tri-mension: Emptiness, then Form, in turn.
    """
    path = [start]
    while len(path) < 12:
        path.append(CYCLE[path[-1]])
    for t in range(12):
        yield path[t], path[(t + 8) % 12], path[(t + 4) % 12]


def edge(u: int) -> Face:
    """The two corners joined by term u."""
    return frozenset(i for i, corner in enumerate(CORNERS) if u in corner)


def term(a: int, b: int) -> int:
    """The term joining two corners."""
    (u,) = CORNERS[a] & CORNERS[b]
    return u


def turn(rotation: Sequence[int]) -> Dict[int, int]:
    """What a rotation of the corners does to the six terms."""
    return {u: term(*(rotation[c] for c in edge(u))) for u in UNITS}


def named(names: Sequence[str]) -> Dict[int, Tuple[str, str]]:
    """Each term as a pair of named centres, given names for the four corners in order."""
    if len(set(names)) != 4:
        raise ValueError('System 4 has four corners: give four different names')
    return {u: tuple(names[c] for c in sorted(edge(u))) for u in UNITS}


if __name__ == '__main__':
    print('bridges as splits of the simplex: (sizes) terms, ways to choose the corners')
    for n in range(4, 9):
        print(f'  System {n}:', ', '.join(f"{'+'.join(map(str, s))}: {t}, {ways(s)}" for s, t in splits(n, 'bridge').items()))
    print('\nSystem 4 tetrahedron')
    for i, corner in enumerate(CORNERS):
        face = {9 - u for u in corner}
        print(f'  corner {i}: terms {sorted(corner)}   opposite face: {sorted(face)}')
    print('  stages:', ' '.join(''.join(map(str, s)) for s in stages()))
    print('  edges:', ', '.join(f"{u} = {''.join(map(str, sorted(edge(u))))}" for u in UNITS))
