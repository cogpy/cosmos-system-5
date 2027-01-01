"""
How the 286 terms of System 8 sit inside the 719 of System 9.

    python3 -m torch_nnn.city            # the counts
    python3 tools/city_figure.py         # docs/figures/city-and-world.svg

Each term of System 8 gives two of System 9: one with a centre round it, which is closed, and
one with a centre beside it, which is open. What is left are the bridges, where several
centres stand side by side and all of them hold something.

System 8 itself falls into halves in the same way. Its closed terms and its open ones are both
System 7 over again. Of its bridges, half have a pair side by side with the rest, which is a
centre that holds one empty centre, and half have none. See docs/ARCHETYPES.md.
"""

from collections import Counter
from functools import lru_cache
from typing import Dict, List, Tuple

from .algebra import kind
from .flips import terms
from .polygraph import Partition, partition
from .world_axis import hold

CITY, WORLD = 8, 9
SEED, PAIR = hold(1), hold(hold(1))        # an empty centre, and a centre that holds one


def twins(m: int) -> Tuple[int, int]:
    """The term with one more centre round it, and with one more beside it."""
    return hold(m), m * SEED


def new(n: int = WORLD) -> List[int]:
    """The bridges: what a System has that the one before does not give it."""
    return [m for m in terms(n) if kind(m) == 'bridge']


def halves(n: int) -> Tuple[List[int], List[int]]:
    """The closed terms with the bridges that have a pair, and the open ones with those that have none."""
    smaller = [twins(m) for m in terms(n - 1)]
    bridges = new(n)
    return ([a for a, _ in smaller] + [m for m in bridges if m % PAIR == 0],
            [b for _, b in smaller] + [m for m in bridges if m % PAIR])


@lru_cache(None)
def total(n: int) -> int:
    """How many terms System n has, without making them: the rooted trees with n + 1 nodes."""
    if n < 1:
        return n + 1
    return sum(total(n - k) * sum(d * total(d - 1) for d in range(1, k + 1) if k % d == 0) for k in range(1, n + 1)) // n


def how_many(n: int) -> Tuple[int, int]:
    """
    The sizes of the halves. Take the pair away from a bridge that has one, and any term two
    Systems down is left that has no empty centre standing alone.
    """
    one = total(n - 1) + (total(n - 2) - total(n - 3) if n > 3 else 0)
    return one, total(n) - one


def sizes() -> Dict[Partition, int]:
    """The bridges of System 9 by the sizes of what stands side by side."""
    return dict(Counter(map(partition, new())))


def main() -> None:
    print(f'System {WORLD}: {total(CITY)} closed + {total(CITY)} open + {len(new())} bridges = {total(WORLD)}')
    for n in range(4, 15):
        one, other = how_many(n)
        print(f'System {n:2}: {one:6} + {other:6} = {total(n):6}{"   equal" if one == other else ""}')


if __name__ == '__main__':
    main()
