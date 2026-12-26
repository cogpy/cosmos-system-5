"""
N-Grams: the enneagram for any number n, after Sigurd Andersen.

n*n points stand on a circle and split in two:

    informing   n points, the multiples of n, which stay still
    resolving   n*n - n points, which move

Both are repeating digits in base b = n*n + 1. Dividing by n gives the informing
points, and dividing by m = n*n - n + 1 gives the resolving ones. For n = 3 that is
thirds and sevenths in base ten: 3 6 9 and 1 4 2 8 5 7.

    n = 3    9 =  3 + 6     m = 7     Campbell's System 4
    n = 7   49 =  7 + 42    m = 43    the count of Pattern Dynamics

Why the resolving points move in sixes
--------------------------------------
One step of long division multiplies the remainder by b, which is n modulo m. Since
n*n - n + 1 = 0 modulo m, n cubed is -1 and n has order six. So a cycle is

    r, nr, nnr, -r, -nr, -nnr

which holds three di-mensions {r, -r}, and two tri-mensions whose remainders add to
zero: every other step, r + nnr - nr = 0. Only where m is a multiple of 3 (n = 2, 5,
8, ...) is there one shorter cycle, of two points.

Hands standing an even number of steps apart are always in the same tri-mension.
That is why Campbell's three Particular sets, four stages apart, fill Form {1, 2, 5}
and Emptiness {4, 7, 8} in turn.

"Adds to zero" is about remainders. The points themselves add to -1 or +1 modulo
n*n, the two tri-mensions of a cycle taking one sign each.

Source: S. L. Andersen, Foundations of Number, Structure, and Pattern (1998),
"Second-Power N-Grams". Reading 49 as Pattern Dynamics is ours, and it is a match of
counts: nothing here says which pattern stands on which point.
"""

from typing import FrozenSet, Iterator, List, Tuple

Cycle = Tuple[int, ...]


def divisor(n: int) -> int:
    """The resolving divisor. Applied again and again, 3 gives 7, then 43, then 1807."""
    return n * n - n + 1


def informing(n: int) -> List[int]:
    return [n * k for k in range(1, n + 1)]


def point(n: int, remainder: int) -> int:
    """Where a remainder stands on the circle: the next digit of remainder / divisor(n)."""
    return (n * n + 1) * remainder // divisor(n)


def remainder_cycles(n: int) -> List[Cycle]:
    """The remainders 1 to divisor(n) - 1, sorted into the cycles of long division."""
    m, seen, out = divisor(n), set(), []
    for first in range(1, m):
        if first not in seen:
            cycle = [first]
            while (r := cycle[-1] * n % m) != first:
                cycle.append(r)
            seen.update(cycle)
            out.append(tuple(cycle))
    return out


def cycles(n: int) -> List[Cycle]:
    """The same cycles as points on the circle."""
    return [tuple(point(n, r) for r in cycle) for cycle in remainder_cycles(n)]


def di_mensions(cycle: Cycle) -> List[FrozenSet[int]]:
    """The points half a cycle apart. They mirror each other and add to n*n."""
    half = len(cycle) // 2
    return [frozenset((cycle[i], cycle[i + half])) for i in range(half)]


def tri_mensions(cycle: Cycle) -> Tuple[FrozenSet[int], FrozenSet[int]]:
    """Every other point of a six-step cycle: its two zero-sum triples."""
    if len(cycle) != 6:
        raise ValueError('only a cycle of six has tri-mensions')
    return frozenset(cycle[0::2]), frozenset(cycle[1::2])


def hands(cycle: Cycle, apart: int = 4, count: int = 3) -> Iterator[Tuple[int, ...]]:
    """Where hands standing this many steps apart are, at each step round the cycle."""
    for t in range(len(cycle)):
        yield tuple(cycle[(t + apart * h) % len(cycle)] for h in range(count))


if __name__ == '__main__':
    for n in range(2, 9):
        sizes = [len(c) for c in cycles(n)]
        parts = ' + '.join(f'{sizes.count(s)} of {s}' for s in sorted(set(sizes), reverse=True))
        print(f'n = {n}: {n * n:2} = {n} + {n * n - n:2}   divisor {divisor(n):2}   cycles: {parts}')
    for n in (3, 7):
        print(f'\nn = {n}: informing', *informing(n))
        for cycle in cycles(n):
            print('  cycle', *cycle, '  tri-mensions', *(sorted(t) for t in tri_mensions(cycle)))
