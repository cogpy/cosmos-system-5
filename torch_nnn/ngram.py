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

One step is a 60 degree turn
----------------------------
The moving points can be laid out flat (see `place`) as two triangles of n(n-1)/2
points, each the half-turn image of the other. One step then turns the whole figure
by 60 degrees, and the two triangles are the two kinds of tri-mension. For n = 3 this
is Andersen's cover figure of two interlocked tetrahedra seen corner-on, whose six
crossing edges are the six terms of `simplex.py`. When n is 2, 5, 8, ... the figure
has a point at its centre, which cannot turn: that is the short cycle.

With the centre added the points number n*n - n + 1. The star with arms of the same
length has 6(n*n - n) + 1 dots:

    n = 3     7 = 1 + 6        star   37
    n = 7    43 = 1 + 6 * 7    star  253 = 1 + 6 * 42

The dotted polygon decides the order
------------------------------------
The still points are the corners of a dotted triangle, square, ... of n sides. Number
the sides from 0. A moving point p = n*gap + step stands behind side `gap`, `step`
places along: its two digits in base n. Then

    a point with step > gap goes to side `step`, place `step - gap`

and mirroring p to n*n - p gives the rest. So the place on one side names the side to
go to next. For n = 3: 1 is side 0 place 1, so next is side 1 place 1, which is 4.

Why: skip the still points and p is number r = (n - 1)*gap + step of the moving ones,
which is its remainder. A step makes that n*r = gap*(n*n - n) + n*step, and as
n*n - n = -1 modulo m, this is n*step - gap. Counted off in sides of n - 1, that is
side `step`, place `step - gap`.

The sides also put the cycles in order. Andersen's first series is the cycles first
met on side 0, his second those first met on side 1, and so on: side k has
n - 2 - 3k of them (see `series`; he gives the first three). In the flat figure they
are rings of the triangle, side 0 the outermost, and the short cycle is the centre.

The points are a matrix
-----------------------
Now number the sides from 1 to n. A moving point is a move: from the side it stands on
to the side it goes to, which is never the same one. All n*n - n moves occur, once each.
So the n*n points are an n by n matrix, from side a (row) to side b (column):

    on the diagonal     the still points, a side with itself     universal
    off the diagonal    the moving points, one side to another   particular

    n = 3       to 1  2  3
    from 1         3  1  2
    from 2         4  6  5        Campbell's universal terms 3, 6, 9 are the diagonal
    from 3         7  8  9

A step has a simpler law here. On a clock of n + 1 hours,

    (a, b)  goes to  (b, b - a)

so the sides visited are a, b, b - a, -a, -b, a - b and then a again: any two numbers
followed by differences come round in six. The mirror image changes every sign, so the
first three say it all. They are the cycle's `profile`, and the middle one is the sum of
the outer two. Swapping rows and columns turns cycles into cycles run backwards.

"Adds to zero" is about remainders. The points themselves add to -1 or +1 modulo
n*n, the two tri-mensions of a cycle taking one sign each.

Sources: S. L. Andersen, Foundations of Number, Structure, and Pattern (1998),
"Second-Power N-Grams" and the cover, and his table "Resolving and Informing patterns
for S-Grams 2 through 11" (2023). The flat layout, the stars, the rule for the
sides and the matrix are ours. So is
reading 49 as Pattern Dynamics and 253 as A Pattern Language, and those are matches
of counts: nothing here says which pattern stands on which point.
"""

from typing import FrozenSet, Iterator, List, Set, Tuple

Cycle = Tuple[int, ...]
Spot = Tuple[int, int, int]  # on a triangular grid: three coordinates that add to 0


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


def next_point(n: int, p: int) -> int:
    """The next point of the cycle, from the side of the dotted polygon and the place on it."""
    gap, step = divmod(p, n)
    if step == 0:
        raise ValueError(f'{p} is a still point')
    if step > gap:
        return n * step + step - gap
    return n * n - next_point(n, n * n - p)


def move(n: int, p: int) -> Tuple[int, int]:
    """The side a point stands on and the side it goes to, from 1 to n. A still point stays."""
    row, place_on = divmod(p - 1, n)
    a, b = row + 1, place_on + 1
    if b == n:
        return a, a
    return a, b if b < a else b + 1


def at(n: int, a: int, b: int) -> int:
    """The point that goes from side a to side b."""
    if a == b:
        return n * a
    return n * (a - 1) + (b if b < a else b - 1)


def matrix(n: int) -> List[List[int]]:
    return [[at(n, a, b) for b in range(1, n + 1)] for a in range(1, n + 1)]


def profile(n: int, cycle: Cycle) -> Tuple[int, ...]:
    """
    The sides visited in the first half of a cycle, as signed hours of a clock of n + 1.
    The second half is the same with every sign changed.
    """
    sides = [move(n, p)[0] for p in cycle[:(len(cycle) + 1) // 2]]
    return tuple(s if 2 * s <= n + 1 else s - n - 1 for s in sides)


def series(n: int) -> List[List[Cycle]]:
    """
    The cycles by the side of the dotted polygon where they are first met.

    These are Andersen's formulas for his first three series, with the side k made a
    variable: the steps on side k start at 2k + 1.
    """
    out = []
    for k in range((n + 1) // 3):
        steps = range(2 * k + 1, n - 1 - k)
        half = [(n * k + s, (n + 1) * s - k, n * (s - k) - k - 1) for s in steps] or [(n * k + 2 * k + 1,)]
        out.append([h + tuple(n * n - p for p in h) for h in half])
    return out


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


def turn(spot: Spot) -> Spot:
    """Turn by 60 degrees about the centre (0, 0, 0)."""
    x, y, z = spot
    return -y, -z, -x


def side(n: int, p: int) -> int:
    """
    Which triangle a moving point is in: 0 or 1.

    Write p = n*gap + step, so that it stands `step` places after a still point. The
    remainders of a tri-mension add to divisor(n) on side 0 and to twice that on side 1.
    """
    gap, step = divmod(p, n)
    if step == 0:
        raise ValueError(f'{p} is a still point')
    return 0 if step > gap else 1


def place(n: int, p: int) -> Spot:
    """Where a moving point lies in the flat figure. Mirror points are half a turn apart."""
    if side(n, p) == 1:
        x, y, z = place(n, n * n - p)
        return -x, -y, -z
    gap, step = divmod(p, n)
    # Distances from the triangle's three sides add to n - 2; measure from its centre
    # instead, in thirds of a grid step so that everything stays whole.
    return tuple(3 * d - (n - 2) for d in (gap, n - 1 - step, step - gap - 1))


def star(n: int) -> Set[Spot]:
    """The dots of the n-th star number: a hexagon of side n and six triangular tips."""
    arm = n - 1
    span = range(-2 * arm, 2 * arm + 1)
    spots = ((x, y, -x - y) for x in span for y in span)
    return {s for s in spots if max(s) <= arm or min(s) >= -arm}


if __name__ == '__main__':
    for n in range(2, 9):
        sizes = [len(c) for c in cycles(n)]
        parts = ' + '.join(f'{sizes.count(s)} of {s}' for s in sorted(set(sizes), reverse=True))
        print(f'n = {n}: {n * n:2} = {n} + {n * n - n:2}   divisor {divisor(n):2}   cycles: {parts}')
    print()
    for n in (3, 7):
        print(f'n = {n}: centre + moving points = {n * n - n + 1}, star = {len(star(n))}')
    for n in (3, 7):
        print(f'\nn = {n}: informing', *informing(n))
        for cycle in cycles(n):
            print('  cycle', *cycle, '  tri-mensions', *(sorted(t) for t in tri_mensions(cycle)))
    print()
    for n in range(3, 12):
        print(f'n = {n:2}: cycles first met on each side', *(len(s) for s in series(n)))
