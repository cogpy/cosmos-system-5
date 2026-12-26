"""
Campbell's "Proliferation of the System": why the pattern repeats every third System.

    python3 -m torch_nnn.proliferation

A term is a bag of closed circles, and a circle is the term inside it. Three moves
build new terms from old ones:

    O   put the whole term inside one more circle      (closed: his objective mode)
    S   set one lone centre beside it                  (open: his subjective mode)
    X   put it inside a circle, and set (()) beside that

O and S add one centre each, X adds three. So three letters of O and S, or one X, all
add three centres, and there are 2^3 + 1 = 9 such moves. Applied to a single centre
they give the nine terms of System 4: the enneagram. Applied to those nine terms they
give 81 terms of System 7: an enneagram of enneagrams. Every third System is one more
turn of the same nine moves, which is the pattern in his Figure 43:

    System 4   the primary creative process & the enneagram
    System 5   complementary objective & subjective enneagrams
    System 6   primary activity of enneagrams
    System 7   enneagram of enneagrams
    System 8   objective and subjective enneagrams of enneagrams
    System 9   a primary activity, each term an enneagram of enneagrams
    System 10  an enneagram, each term an enneagram of enneagrams

System 4 is exactly its enneagram. From System 5 on the enneagrams leave some terms
over. System 5 has 20 terms, and two of them, both bridges, are in neither enneagram.
From there every term left over is O or S of one left over in the System before, or a
new bridge.
"""

from functools import lru_cache
from typing import Callable, Dict, FrozenSet, List, Tuple

Term = Tuple['Term', ...]
Move = Callable[[Term], Term]

CENTRE: Term = ((),)  # System 1: one circle with nothing inside


@lru_cache(None)
def terms(n: int) -> FrozenSet[Term]:
    """Every term of System n, by direct enumeration."""
    if n == 0:
        return frozenset({()})
    return frozenset(tuple(sorted(rest + (circle,)))
                     for k in range(1, n + 1) for circle in terms(k - 1) for rest in terms(n - k))


def O(t: Term) -> Term:
    return (t,)


def S(t: Term) -> Term:
    return tuple(sorted(t + ((),)))


def X(t: Term) -> Term:
    return tuple(sorted((t, CENTRE)))


def kind(t: Term) -> str:
    return 'closed' if len(t) == 1 else 'open' if () in t else 'bridge'


def words(length: int) -> Dict[str, Move]:
    """All moves of that many O and S. The letters act from left to right."""
    moves: Dict[str, Move] = {'': lambda t: t}
    for _ in range(length):
        moves = {w + name: (lambda t, f=f, g=g: g(f(t)))
                 for w, f in moves.items() for name, g in (('O', O), ('S', S))}
    return moves


ENNEAGRAM: Dict[str, Move] = {**words(3), 'X': X}


def elaborate(moves: Dict[str, Move], base: FrozenSet[Term]) -> FrozenSet[Term]:
    return frozenset(move(t) for move in moves.values() for t in base)


def chart(top: int = 10) -> List[dict]:
    """
    One row per System from 4 up: how many terms its enneagrams should have if none
    coincide, how many they do have, and what they leave over.
    """
    rows = []
    for n in range(4, top + 1):
        whole, extra = divmod(n - 4, 3)
        reached = frozenset({CENTRE})
        for _ in range(whole + 1):
            reached = elaborate(ENNEAGRAM, reached)
        reached = elaborate(words(extra), reached)
        left = terms(n) - reached
        rows.append({'system': n, 'enneagrams': f"{2 ** extra} x 9^{whole + 1}",
                     'expected': 2 ** extra * 9 ** (whole + 1), 'reached': reached,
                     'terms': len(terms(n)), 'left': left,
                     'kinds': {k: sum(kind(t) == k for t in left) for k in ('closed', 'open', 'bridge')}})
    return rows


def main() -> None:
    print(f"{'System':>6}  {'enneagrams':<10} {'reached':>7} {'terms':>6} {'left over':>9}   closed / open / bridge")
    for row in chart():
        print(f"{row['system']:>6}  {row['enneagrams']:<10} {len(row['reached']):>7} {row['terms']:>6} "
              f"{len(row['left']):>9}   {' / '.join(map(str, row['kinds'].values()))}")


if __name__ == '__main__':
    main()
