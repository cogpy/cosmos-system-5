"""
Systems 1 to 10 as one polygraph: how each System grows out of the one below.

    python3 -m torch_nnn.polygraph                 # the counts, and the weights of each System
    python3 -m torch_nnn.polygraph 5+5 529 T3      # a partition, a Matula number or a code
    python3 -m torch_nnn.polygraph --page          # docs/POLYGRAPH.md and docs/polygraph/

A polygraph has points, arrows between points, and faces between paths of arrows.

Points      Each System n has three sorts. Its terms are the rooted trees with n + 1 nodes (A000081).
            Its partitions are those of n (A000041), and the partition of a term is the sizes of its
            outermost circles. Its orbits are the free trees with n + 1 nodes (A000055), and the orbit
            of a term is everything that flips can turn it into.

Growing     n -> n + 1. Put one more circle, with nothing in it, in any of the n + 1 spaces of a term,
            each as likely as the next. A way of reaching a term is a history, there are n! of them,
            and a term that h of them reach has the weight

                h / n!  =  (n + 1) / (gamma(m) * |Aut m|)

            gamma multiplies the sizes of all subtrees. It is the weight of the tree in a B-series.

Flipping    n -> n. Turning a circle with k centres in it, itself included, multiplies the number of
            histories by k / (n + 1 - k), counting each place to stand as one. So the odds of a flip
            are in the partition alone.

Filling     k - 1 -> n. A circle of size k holds a term of System k - 1, and given the sizes, each
            circle is filled on its own with the weights of that System. So m = product of p(m_i).

Faces       Growing in two places can be done in either order. Growing and then taking the partition,
            or the orbit, is the same as taking it and then growing: both are again a chance process
            that needs nothing else from the term. A partition has the weight 1 / z, which is the
            share of the permutations of n whose cycles have those lengths.

Lowest      Every flip changes the Matula number, unless both sides of it are the same tree. In each
            of the 435 orbits exactly one term is lower than all its flips, so going down by flips
            always ends there. That number names the orbit here. It is a fact about these Systems,
            checked one by one, not a theorem.
"""

import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from math import factorial, prod
from pathlib import Path
from typing import Callable, Dict, Hashable, Iterator, List, NamedTuple, Tuple

from .algebra import automorphisms
from .faces import SYSTEM_3, TERMS
from .flips import flips, groups, terms
from .interfaces import NAMES, Term, centres, matula, parse
from .matula import nth_prime, prime_factorization, prime_index

Partition = Tuple[int, ...]
LAST = 10

# Campbell's own words for the terms of the first three Systems, in A Fisherman's Guide (1985).
FIRST: Dict[str, Tuple[str, str]] = {
    'S1': ('(1)', 'Universal Wholeness'),
    'S2-1': ('((1)2)', 'Perceptive Wholeness, Objective Mode'), 'S2-2': ('(1)(2)', 'Perceptive Wholeness, Subjective Mode'),
    **{f'S3-{k}': (SYSTEM_3[k], name) for k, name in enumerate(('Discretion', 'Means', 'Goal', 'Consequence'), 1)}}


class Named(NamedTuple):
    code: str
    name: str
    term: Term


@lru_cache(maxsize=None)
def _names() -> Dict[int, Named]:
    out = {matula(parse(text)): Named(code, name, parse(text)) for code, (text, name) in FIRST.items()}
    out.update({matula(term): Named(code, name, term) for code, (term, name) in TERMS.items()})
    return out


def called(m: int) -> Named:
    """The code and the name of a term, and its nesting with Campbell's numbers or those carried on from them."""
    return _names()[m]


# --- one term ---------------------------------------------------------------------------------

def inside(m: int) -> List[int]:
    """What each outermost circle holds, as the Matula number of a term of a smaller System. 1 is nothing."""
    return [prime_index(p) for p, v in (prime_factorization(m) if m > 1 else []) for _ in range(v)]


@lru_cache(maxsize=None)
def size(m: int) -> int:
    """The nodes of the tree: the centres and the outside."""
    return 1 + sum(map(size, inside(m)))


@lru_cache(maxsize=None)
def gamma(m: int) -> int:
    """The tree factorial: the sizes of all subtrees multiplied together."""
    return size(m) * prod(map(gamma, inside(m)))


def partition(m: int) -> Partition:
    return tuple(sorted(map(size, inside(m)), reverse=True))


@lru_cache(maxsize=None)
def histories(m: int) -> int:
    """In how many orders its circles can be put in, one at a time, counting alike circles once."""
    return factorial(size(m)) // (gamma(m) * automorphisms(m))


def weight(m: int) -> Fraction:
    return Fraction(histories(m), factorial(size(m) - 1))


@lru_cache(maxsize=None)
def grow(m: int) -> Dict[int, int]:
    """The terms one more circle can make, and in how many of the spaces of m it makes each."""
    out = Counter({2 * m: 1})
    for p, v in prime_factorization(m) if m > 1 else []:
        for k, ways in grow(prime_index(p)).items():
            out[m // p * nth_prime(k)] += v * ways
    return dict(out)


def spaces(m: int) -> int:
    """How many spaces of m are really different, when alike ones are counted once."""
    return 1 + sum(spaces(k) for k in set(inside(m)))


def down(m: int) -> List[int]:
    """From m to the lowest term of its orbit, always by the flip that goes lowest."""
    way = [m]
    while True:
        best = min(flips(way[-1]).values(), default=way[-1])
        if best >= way[-1]:
            return way
        way.append(best)


@lru_cache(maxsize=None)
def lowest(m: int) -> int:
    return down(m)[-1]


def balanced(m: int) -> bool:
    """Whether no circle has more than half of all nodes in it. Every orbit has one or two such terms."""
    return 2 * max(partition(m), default=0) <= size(m)


# --- the two projections ----------------------------------------------------------------------

def sort_of(p: Partition) -> str:
    """
    Closed is one circle round all the rest, and open has a circle on its own. A bridge is called by
    its smallest circle: 7 + 3 is a 3-bridge. Two circles of k first fit in System 2k, so that is where
    the k-bridges begin, and growing takes a bridge up by one kind at most, or makes it open.
    """
    return 'closed' if len(p) == 1 and p[0] > 1 else 'open' if p[-1] == 1 else f'{p[-1]}-bridge'


def share(p: Partition) -> Fraction:
    """1 / z: the share of permutations whose cycles have these lengths."""
    return Fraction(1, prod(k ** v * factorial(v) for k, v in Counter(p).items()))


def grow_partition(p: Partition) -> Dict[Partition, int]:
    """A new circle stands alone in one of the n + 1 spaces, and otherwise makes one of the parts larger."""
    out = Counter({(*p, 1): 1})
    for k, v in Counter(p).items():
        rest = list(p)
        rest.remove(k)
        out[tuple(sorted([*rest, k + 1], reverse=True))] += k * v
    return dict(out)


def projected(n: int, onto: Callable[[int], Hashable]) -> Dict[Hashable, Dict[Hashable, int]]:
    """
    How System n grows when only onto(term) is looked at. It fails unless every term that looks the
    same also grows the same, which is what makes the result a chance process of its own.
    """
    out: Dict[Hashable, Dict[Hashable, int]] = {}
    for m in terms(n):
        seen: Counter = Counter()
        for x, ways in grow(m).items():
            seen[onto(x)] += ways
        if out.setdefault(onto(m), dict(seen)) != dict(seen):
            raise ValueError(f'{onto(m)} does not grow in one way')
    return out


def filled(m: int) -> Fraction:
    """The weight of m from its partition and what fills each circle, each by the weights of its own System."""
    held = Counter(inside(m))
    ways = prod(factorial(v) for v in Counter(partition(m)).values()) // prod(factorial(v) for v in held.values())
    return share(partition(m)) * ways * prod((weight(k) ** v for k, v in held.items()), start=Fraction(1))


# --- orbits -----------------------------------------------------------------------------------

def neighbours(m: int) -> Dict[int, List[int]]:
    """The free tree of m, as the nodes next to each node."""
    out: Dict[int, List[int]] = {}

    def visit(k: int, above: int) -> None:
        here = len(out)
        out[here] = [above] if above >= 0 else []
        if above >= 0:
            out[above].append(here)
        for x in inside(k):
            visit(x, here)
    visit(m, -1)
    return out


def trimmed(tree: Dict[int, List[int]]) -> Dict[int, List[int]]:
    """The tree without its leaves."""
    keep = {v for v, next_to in tree.items() if len(next_to) > 1}
    return {v: [u for u in tree[v] if u in keep] for v in keep}


def along(tree: Dict[int, List[int]]) -> List[int]:
    """The nodes of a chain from one end to the other."""
    here = next(v for v, next_to in tree.items() if len(next_to) < 2)
    way, before = [here], -1
    while len(way) < len(tree):
        here, before = next(u for u in tree[here] if u != before), here
        way.append(here)
    return way


def shape(m: int) -> str:
    """What the free tree looks like, in the usual words, with numbers that say which one it is where they can."""
    tree = neighbours(m)
    degree = {v: len(next_to) for v, next_to in tree.items()}
    hubs = [v for v, d in degree.items() if d > 2]
    if not hubs:
        return f'chain of {len(tree)}'
    if max(degree.values()) == len(tree) - 1:
        return f'star of {len(tree) - 1}'
    if len(hubs) == 1:
        def leg(v: int, before: int) -> int:
            return 1 + sum(leg(u, v) for u in tree[v] if u != before)
        return f"spider with legs {', '.join(map(str, sorted((leg(v, hubs[0]) for v in tree[hubs[0]]), reverse=True)))}"
    core = trimmed(tree)
    if all(len(next_to) < 3 for next_to in core.values()):
        leaves = [degree[v] - len(core[v]) for v in along(core)]
        words = 'double star' if len(core) == 2 else 'caterpillar'
        return f"{words} with leaves {', '.join(map(str, max(leaves, leaves[::-1])))}"
    return 'lobster' if all(len(next_to) < 3 for next_to in trimmed(core).values()) else 'branched tree'


class Orbit(NamedTuple):
    system: int
    lowest: int
    members: Tuple[int, ...]       # lowest Matula number first
    shape: str

    @property
    def histories(self) -> int:
        return sum(map(histories, self.members))


@lru_cache(maxsize=None)
def orbits(n: int) -> Tuple[Orbit, ...]:
    """The orbits of System n, by the lowest number in each."""
    found = [tuple(sorted(g)) for g in groups(n)]
    return tuple(Orbit(n, g[0], g, shape(g[0])) for g in sorted(found))


@lru_cache(maxsize=None)
def partitions(n: int) -> Tuple[Tuple[Partition, Tuple[int, ...]], ...]:
    """The partitions of n, one whole first, each with its terms. Those of one orbit are together."""
    held = defaultdict(list)
    for m in terms(n):
        held[partition(m)].append(m)
    return tuple((p, tuple(sorted(held[p], key=lambda m: (lowest(m), m)))) for p in sorted(held, reverse=True))


# --- in words ---------------------------------------------------------------------------------

HOW_MANY = ('no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten')


def listed(words: List[str]) -> str:
    return ' and '.join([', '.join(words[:-1]), words[-1]] if len(words) > 1 else words)


def plus(p: Partition) -> str:
    return ' + '.join(map(str, p))


def holds(m: int) -> str:
    """What fills a circle, said as the smaller term it is arranged as."""
    few = {2: 'one centre', 3: 'one centre inside another', 4: 'two centres side by side'}
    code, name, _ = called(m)
    return few.get(m) or (f'{code}, {name}' if size(m) < 6 else code)


def made_of(term: Term) -> str:
    """The outermost centres of a term and what is arranged inside each."""
    names = NAMES.get(sum(1 for _ in centres(term)), {})
    alone = sorted(c.n for c in term if not c.inside)
    by_what = defaultdict(list)
    for c in sorted(term, key=lambda c: c.n):
        if c.inside:
            by_what[matula(c.inside)].append(c.n)

    def who(numbers: List[int]) -> str:
        return listed([f'{names[n]}({n})' if names else f'({n})' for n in numbers])
    said = [f"{who(numbers)} {'each hold' if len(numbers) > 1 else 'holds'} {holds(m)}" for m, numbers in by_what.items()]
    if alone:
        said.append(f"{who(alone)} {'stand' if len(alone) > 1 else 'stands'} alone")
    return '; '.join(said) + '.'


def place(m: int) -> str:
    """Where a term is in its orbit, and how many histories lead to it."""
    way, n = down(m), size(m) - 1
    mirrored = ' One of its flips gives the same term back.' if m in flips(m).values() else ''
    turns = f"{HOW_MANY[len(way) - 1]} flip{'s' if len(way) > 2 else ''} from its lowest term, {called(way[-1]).code}" if len(way) > 1 else 'of which it is the lowest term'
    many = histories(m)
    return f"In orbit {way[-1]}, a {shape(m)}, {turns}.{mirrored} {many:,} of {factorial(n):,} histories lead{'s' if many == 1 else ''} to it."


def placed(term: Term) -> str:
    """A term by its partition, what fills it, its orbit and its weight. The line under each term on the System pages."""
    m = matula(term)
    return f'**{plus(partition(m))}.** {made_of(term)} {place(m)}'


# --- the command ------------------------------------------------------------------------------

def find(text: str) -> Iterator[str]:
    by_code = {called(m).code: m for n in range(1, LAST + 1) for m in terms(n)}
    if '+' in text:
        p = tuple(sorted(map(int, text.split('+')), reverse=True))
        held = dict(partitions(sum(p)))[p]
        yield f'{plus(p)}, {sort_of(p)}: {len(held)} terms in {len({lowest(m) for m in held})} orbits, weight {share(p)}'
        for m in held:
            yield f'  {lowest(m):6} {m:7} {called(m).code:19} {called(m).name}'
        return
    m = by_code.get(text) or int(text)
    yield f'{called(m).code} {called(m).name}'
    yield f'  {m} = {" x ".join(f"p({k})" for k in inside(m))}, {plus(partition(m))}, {sort_of(partition(m))}, weight {weight(m)}'
    yield f'  {place(m)}'
    for p, x in flips(m).items():
        k = size(prime_index(p))
        yield f'  flips to  {called(x).code:19} {x:7}  odds {k} : {size(m) - k}'
    if size(m) <= LAST:
        for x, ways in sorted(grow(m).items()):
            yield f'  grows to  {called(x).code:19} {x:7}  {ways} in {size(m)}'


def main() -> None:
    if '--page' in sys.argv:
        from .polygraph_page import write_pages
        write_pages(Path(__file__).resolve().parent.parent / 'docs')
        return
    if sys.argv[1:]:
        for text in sys.argv[1:]:
            print('\n'.join(find(text)))
        return
    sorts = ['closed', 'open'] + [f'{k}-bridge' for k in range(2, LAST // 2 + 1)]
    print('System  partitions  terms  orbits  grows  ' + ''.join(f'{s:>9}' for s in sorts))
    for n in range(1, LAST + 1):
        of: Counter = Counter()
        for p, _ in partitions(n):
            of[sort_of(p)] += share(p)
        print(f"{n:6}{len(partitions(n)):12}{len(terms(n)):7}{len(orbits(n)):8}{sum(len(grow(m)) for m in terms(n)) if n < LAST else '':>7}  "
              + ''.join(f'{float(of[s]):9.3f}' if of[s] else ' ' * 9 for s in sorts))


if __name__ == '__main__':
    main()
