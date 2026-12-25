"""
Systems as algebra: every count and symmetry of System n from one equation.

Let T(x) = sum a(n) x^n count rooted trees by nodes; System n is the x^(n+1) term.

  Euler product   T = x * prod_p 1 / (1 - x^nodes(p))         p over the primes
                  A Matula number is a product of primes, one per branch, so T is
                  a zeta function whose "size" is the node count.

  Open            x T        the factor at p = 2: the root holds a leaf
  Closed          x T        the primes: grafting a new root under m gives prime(m)
  Bridges         B = (1 - 2x) T - x + x^2,   so   T = (x - x^2 + B) / (1 - 2x)
                  x^2 is the one tree that is both open and closed (Matula 2)

  Otter           free = T - (T(x)^2 - T(x^2)) / 2
                  The subtracted part counts edges whose two sides differ. At
                  T(x^2) the two sides are the same tree.

  p-adic          In m, the valuation v_p(m) is how many copies of branch p the root
                  has, and |Aut(m)| = prod_p v_p(m)! * |Aut(index(p))|^v_p(m)

  Why open and closed are equal
                  Fix a free tree. Closed rootings are Aut-orbits of leaves, open
                  ones are orbits of the leaves' neighbors. Leaves sharing a neighbor
                  can be swapped, so the two sets of orbits correspond one to one.

  Partitions      A tree with n + 1 nodes is a partition of n whose parts are again
                  partitioned, all the way down. Limiting the depth gives a ladder:
                    depth 1   the integer n itself, one tree each
                    depth 2   partitions of n, a modular rung (1/eta times a power of x)
                    no limit  all trees
                  The kind of a term shows in its partition alone: closed is [n],
                  open has a part 1, a bridge has neither. See `heatmap`.

Service numbers live in Z/9, see `address`.
"""

from fractions import Fraction
from math import comb, factorial, gcd
from typing import Dict, List, Tuple

from .matula import a000081, prime_factorization, prime_index

Series = List[int]


def trees(order: int) -> Series:
    """T(x) up to x^order."""
    return [a000081(n) for n in range(order + 1)]


def nested_partitions(order: int, depth: int) -> Series:
    """
    Rooted trees of height at most `depth`, by nodes.

    One step is T -> x * prod_k (1 - x^k)^(-T[k]), a gas of bosons whose modes are
    the states of the step before. Its fixed point is T(x).
    """
    t = [int(n == 1) for n in range(order + 1)]
    for _ in range(depth):
        out = [int(n == 1) for n in range(order + 1)]
        for k in range(1, order + 1):
            out = [sum(comb(t[k] + j - 1, j) * out[n - j * k] for j in range(n // k + 1)) if t[k] else out[n]
                   for n in range(order + 1)]
        t = out
    return t


def heatmap(n: int) -> Dict[Tuple[int, ...], int]:
    """How many trees with n + 1 nodes lie over each partition of n."""
    def parts(left: int, most: int):
        if left == 0:
            yield ()
        for p in range(min(left, most), 0, -1):
            for rest in parts(left - p, p):
                yield (p,) + rest

    out = {}
    for partition in parts(n, n):
        ways = 1
        for p in set(partition):
            ways *= comb(a000081(p) + partition.count(p) - 1, partition.count(p))
        out[partition] = ways
    return out


def _square(s: Series) -> Series:
    return [sum(s[i] * s[n - i] for i in range(n + 1)) for n in range(len(s))]


def bridges(order: int) -> Series:
    """B(x) = (1 - 2x) T(x) - x + x^2."""
    t = trees(order)
    b = [t[n] - 2 * t[n - 1] if n else 0 for n in range(order + 1)]
    for power, c in ((1, -1), (2, 1)):
        if power <= order:
            b[power] += c
    return b


def self_other_pairs(order: int) -> Tuple[Series, Series]:
    """Ways to join two rooted trees by an edge: (the two differ, the two are the same)."""
    t = trees(order)
    same = [t[n // 2] if n % 2 == 0 else 0 for n in range(order + 1)]
    return [(s - d) // 2 for s, d in zip(_square(t), same)], same


def free_trees(order: int) -> Series:
    """Otter's dissymmetry theorem."""
    differ, _ = self_other_pairs(order)
    return [r - d for r, d in zip(trees(order), differ)]


def kind(m: int) -> str:
    """Open, closed or bridge, read from the valuations of a Matula number m > 1."""
    factors = prime_factorization(m)
    if factors[0][0] == 2:
        return 'open'
    return 'closed' if factors[0][1] == 1 and len(factors) == 1 else 'bridge'


def automorphisms(m: int) -> int:
    """|Aut| of a rooted tree, from the valuations of its Matula number."""
    out = 1
    for p, v in prime_factorization(m) if m > 1 else []:
        out *= factorial(v) * automorphisms(prime_index(p)) ** v
    return out


def j_fraction(moments: List[int], depth: int) -> Tuple[List[Fraction], List[Fraction]]:
    """
    Coefficients (b, l) of m(x) = m0 / (1 - b0 x - l1 x^2 / (1 - b1 x - l2 x^2 / ...)).

    They are the diagonal and off-diagonal of a tridiagonal transfer matrix whose
    closed walks have these moments. Needs 2 * depth moments. For the Motzkin
    numbers every coefficient is 1, and cutting off at depth N leaves the
    eigenvalues 1 + 2 cos(k pi / (N + 1)): sums of roots of unity.
    """
    prev, cur = [Fraction(0)] * (2 * depth), [Fraction(x) for x in moments[:2 * depth]]
    b, l = [cur[1] / cur[0]], []
    for k in range(1, depth):
        last = l[-1] if l else 0
        new = [Fraction(0)] * (2 * depth)
        for j in range(k, 2 * depth - k):
            new[j] = cur[j + 1] - b[-1] * cur[j] - last * prev[j]
        l.append(new[k] / cur[k - 1])
        b.append(new[k + 1] / new[k] - cur[k] / cur[k - 1])
        prev, cur = cur, new
    return b, l


# --- service numbers in Z/9 ---------------------------------------------------

UNITS = [u for u in range(1, 9) if gcd(u, 9) == 1]
ZERO_DIVISORS = [3, 6, 9]

TRIADS: Dict[int, str] = {3: 'cerebral', 6: 'somatic', 9: 'autonomic'}
DIMENSIONS: Dict[int, str] = {1: 'performance', 2: 'potential', 4: 'commitment'}


def address(z: int, u: int) -> Tuple[str, str, str]:
    """
    (triad, dimension, pole) of a System 5 service.

    The six particular terms 1 2 4 5 7 8 are the units mod 9, and the triads 3 6 9
    are the zero divisors, so the 18 services are {3, 6, 9} x units. A dimension is
    a pair {u, -u}, and u -> -u always swaps its poles, told apart mod 3. Calling
    {2, 5, 8} open and the squares {1, 4, 7} closed is a convention.
    """
    return TRIADS[z], DIMENSIONS[min(u, 9 - u)], 'open' if u % 3 == 2 else 'closed'


if __name__ == '__main__':
    N = 10
    t, b, f = trees(N), bridges(N), free_trees(N)
    differ, same = self_other_pairs(N)
    print('system  terms = open + closed + bridge   free   edges between unlike / like sides')
    for n in range(3, N + 1):
        print(f'{n - 1:>6}  {t[n]:>5} = {t[n-1]:>4} + {t[n-1]:>6} + {b[n]:>6}  {f[n]:>5}   {differ[n]:>6} / {same[n]}')
