"""
Alexander's 253 patterns among the 719 terms of System 9.

    python3 -m torch_nnn.apl_world 127        # the term that belongs to a pattern
    python3 -m torch_nnn.apl_world --chance   # the same with the links shuffled, 200 times
    python3 -m torch_nnn.apl_world --orders   # with other ways to choose the eight
    python3 -m torch_nnn.apl_world --page     # docs/APL_WORLD.md and docs/apl_world/

A pattern is taken with the eight that are nearest to it by Alexander's own links: those it is
linked to first, and then those that they are linked to, each time by nearness in number. Put
each of the nine inside one it helps to complete, as apl.py does for the sequences, and they
are a term of System 9.

A pattern often helps to complete several of the other eight, so most nines can be nested in
many ways. Inside the nearest one is the plain reading, and patterns then share terms. But
every pattern can have a term that no other has if some are put inside one that is further
off. seats() does that with as few moved as possible, which leaves 719 - 253 = 466 terms.
"""

import heapq
import random
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate
from pathlib import Path
from typing import Callable, Dict, Hashable, List, Mapping, NamedTuple, Optional, Sequence, Set, Tuple

from .algebra import kind
from .apl import CATEGORIES, GROUPS, LARGER, Choice, holders, nest, term, title
from .flips import terms
from .interfaces import matula, write
from .matula import nth_prime
from .polygraph import lowest

PATTERNS = range(1, 254)
Links = Mapping[int, Sequence[int]]


def both_ways(larger: Links) -> Dict[int, Set[int]]:
    out: Dict[int, Set[int]] = {p: set(q) for p, q in larger.items()}
    for p, above in larger.items():
        for q in above:
            out[q].add(p)
    return out


LINKED = both_ways(LARGER)


# Who comes first among those that are equally many links away. Only the first is used. The others are to see what depends on it.
ORDERS: Dict[str, Callable[[int, int, Mapping[int, Set[int]]], Tuple[int, int]]] = {
    'nearest number': lambda p, q, linked: (abs(q - p), q),
    'nearest number, later first': lambda p, q, linked: (abs(q - p), -q),
    'larger patterns first': lambda p, q, linked: (q > p, abs(q - p)),
    'smaller patterns first': lambda p, q, linked: (q < p, abs(q - p)),
    'most links in common': lambda p, q, linked: (-len(linked[p] & linked[q]), 1000 * abs(q - p) + q),
    'farthest number': lambda p, q, linked: (-abs(q - p), q)}


def gather(p: int, linked: Mapping[int, Set[int]], order: str = 'nearest number', many: int = 9) -> Tuple[int, ...]:
    """A pattern and its nearest, by links away and then in the order given. Fewer if it is cut off from the rest."""
    held, seen, ring = [p], {p}, {p}
    while len(held) < many and ring:
        ring = {q for r in ring for q in linked[r]} - seen
        seen |= ring
        held += sorted(ring, key=lambda q: ORDERS[order](p, q, linked))[:many - len(held)]
    return tuple(sorted(held))


@lru_cache(None)
def nine(p: int) -> Tuple[int, ...]:
    return gather(p, LINKED)


def nearest(p: int) -> int:
    """The term of a pattern's nine with each inside the nearest it helps to complete."""
    return matula(term(nine(p)))


# --- every way to nest a few patterns ---------------------------------------------------------

def _ways(patterns: Sequence[int], held: Mapping[int, Sequence[int]]) -> Dict[int, Tuple[int, Tuple[int, ...]]]:
    """
    Each term the patterns can make, with the fewest that are not inside their nearest, and a
    way to do it. What is inside a pattern always comes later, so going backwards every pattern
    is complete when it is put away, and only what each holds so far has to be kept.
    """
    order = sorted(patterns)
    place = {p: i + 1 for i, p in enumerate(order)}
    states: Dict[Tuple[int, ...], Tuple[int, Tuple[int, ...]]] = {(1,) * (len(order) + 1): (0, ())}
    for p in reversed(order):
        above: Dict[Tuple[int, ...], Tuple[int, Tuple[int, ...]]] = {}
        for state, (moved, way) in states.items():
            me = nth_prime(state[place[p]])
            for q in sorted(held[p], reverse=True) or (0,):
                new = list(state)
                new[place.get(q, 0)] *= me
                new[place[p]] = 0
                found = moved + bool(held[p] and q != max(held[p])), (q, *way)
                if tuple(new) not in above or found[0] < above[tuple(new)][0]:
                    above[tuple(new)] = found
        states = above
    return {state[0]: found for state, found in states.items()}


@lru_cache(None)
def _nested(patterns: Tuple[int, ...]) -> Dict[int, Tuple[int, Tuple[int, ...]]]:
    return _ways(patterns, holders(patterns))


def nestings(patterns: Sequence[int]) -> Dict[int, int]:
    """Each term the links allow, and how many patterns have to move from their nearest for it."""
    return {m: moved for m, (moved, _) in _nested(tuple(patterns)).items()}


def choice(patterns: Sequence[int], m: int) -> Choice:
    """A way to make the term with the fewest moved."""
    return dict(zip(sorted(patterns), _nested(tuple(patterns))[m][1]))


# --- a term for each --------------------------------------------------------------------------

Cost = Mapping[Hashable, Mapping[int, int]]


def best(cost: Cost) -> Tuple[Optional[Dict], Dict, Dict[int, int]]:
    """
    One of its options for each, no two the same, at the least cost in all. With it come the
    prices that prove it: none is over the cost of an option, and together they come to the total.
    """
    row: Dict = defaultdict(int)
    column: Dict[int, int] = defaultdict(int)
    has: Dict = {}
    taken: Dict[int, Hashable] = {}
    for start in cost:
        far: Dict[int, int] = {}
        back: Dict[int, Hashable] = {}
        done: Set[int] = set()
        heap: List[Tuple[int, int]] = []
        here, gone = start, 0
        while True:
            for m, c in cost[here].items():
                there = gone + c - row[here] - column[m]
                if m not in done and there < far.get(m, there + 1):
                    far[m], back[m] = there, here
                    heapq.heappush(heap, (there, m))
            while heap and heap[0][1] in done:
                heapq.heappop(heap)
            if not heap:
                return None, {}, {}
            gone, m = heapq.heappop(heap)
            done.add(m)
            if m not in taken:
                break
            here = taken[m]
        row[start] += gone
        for k in done - {m}:
            row[taken[k]] += gone - far[k]
            column[k] -= gone - far[k]
        while True:
            here = back[m]
            taken[m], has[here], m = here, m, has.get(here)
            if here == start:
                break
    return {p: has[p] for p in cost}, dict(row), dict(column)


@lru_cache(None)
def _best() -> Tuple[Dict[int, int], Dict[int, int], Dict[int, int]]:
    return best({p: nestings(nine(p)) for p in PATTERNS})


def seats() -> Dict[int, int]:
    """A term for each pattern that no other pattern has, with as few moved as can be."""
    return _best()[0]


def left() -> List[int]:
    """The terms of System 9 that no pattern has."""
    return sorted(set(terms(9)) - set(seats().values()))


def settled() -> Tuple[Set[int], Set[int]]:
    """
    There is more than one best seating. These are the terms that are taken in all of them, and
    those that are taken in none. Patterns can only change among options worth exactly their
    price, and a term can only be left empty if it has no price.
    """
    found, row, column = _best()
    onward = {m: {x for x, c in nestings(nine(p)).items() if row[p] + column.get(x, 0) == c} for p, m in found.items()}
    backward: Dict[int, Set[int]] = defaultdict(set)
    for m, others in onward.items():
        for x in others:
            backward[x].add(m)

    def along(start: Set[int], ways: Mapping[int, Set[int]]) -> Set[int]:
        seen, todo = set(start), list(start)
        while todo:
            new = ways.get(todo.pop(), set()) - seen
            seen |= new
            todo += new
        return seen
    empty, used = set(left()), set(found.values())
    loose = {m for m in used if not column.get(m, 0)}
    return used - (loose & along(empty, backward)), empty - along(loose, onward)


# --- is it more than chance? ------------------------------------------------------------------

NOWHERE = 1000      # what it costs to be left without a term


class Reach(NamedTuple):
    plain: int                 # different terms with each inside its nearest
    closed: int
    open: int
    bridge: int
    any_way: int               # different terms with any nesting the links allow
    seated: int                # patterns that can have a term of their own at the same time
    moved: int                 # and how many are not inside their nearest for that


def reach(larger: Links, order: str = 'nearest number', many: int = 9) -> Reach:
    linked = both_ways(larger)
    cost, plain = {}, []
    for p in larger:
        held = gather(p, linked, order, many)
        inside = {q: [r for r in larger[q] if r in held] for q in held}
        if len(held) < many:
            continue
        ways = _ways(held, inside)
        cost[p] = {m: moved for m, (moved, _) in ways.items()} | {-p: NOWHERE}
        plain.append(matula(nest({q: max(r) if r else 0 for q, r in inside.items()})))
    kinds = Counter(map(kind, plain))
    found = {p: m for p, m in (best(cost)[0] or {}).items() if m > 0}
    return Reach(len(set(plain)), kinds['closed'], kinds['open'], kinds['bridge'], sum(m > 0 for m in set().union(*cost.values())),
                 len(found), sum(cost[p][m] for p, m in found.items()))


def by_orbit(larger: Links, many: int) -> Counter:
    """How many patterns have their plain reading in each orbit, by its lowest number, when each is taken with many - 1 others."""
    linked, found = both_ways(larger), Counter()
    for p in larger:
        held = set(gather(p, linked, many=many))
        if len(held) == many:
            found[lowest(matula(nest({q: max((r for r in larger[q] if r in held), default=0) for q in sorted(held)})))] += 1
    return found


def together(of: Mapping[int, Hashable], groups: Sequence[Sequence[int]]) -> int:
    """How many pairs in the same group have the same value."""
    return sum(of[a] == of[b] for g in groups for i, a in enumerate(g) for b in g[i + 1:])


def shuffled(rnd: random.Random) -> Dict[int, List[int]]:
    """Each pattern with as many larger ones as it has, and as near as links are, but not which."""
    steps = [p - q for p, above in LARGER.items() for q in above]
    out = {}
    for p, above in LARGER.items():
        new: Set[int] = set()
        while len(new) < len(above):
            step = rnd.choice(steps)
            if step < p:
                new.add(p - step)
        out[p] = sorted(new)
    return out


def swapped(rnd: random.Random, near: int = 10) -> Dict[int, List[int]]:
    """
    A stricter shuffle. Two links trade their larger ends, over and over, when those are at most
    `near` apart. Every pattern keeps how many it helps and how many help it, and roughly where.
    """
    links = [(p, q) for p, above in LARGER.items() for q in above]
    there = set(links)
    for _ in range(20 * len(links)):
        i, j = rnd.randrange(len(links)), rnd.randrange(len(links))
        (a, b), (c, d) = links[i], links[j]
        if b != d and abs(b - d) <= near and d < a and b < c and (a, d) not in there and (c, b) not in there:
            there -= {(a, b), (c, d)}
            there |= {(a, d), (c, b)}
            links[i], links[j] = (a, d), (c, b)
    out: Dict[int, List[int]] = {p: [] for p in LARGER}
    for p, q in sorted(there):
        out[p].append(q)
    return out


SHUFFLES = {'loose': shuffled, 'strict': swapped}


def chance(trials: int, how: str = 'strict', order: str = 'nearest number', seed: int = 0) -> List[Reach]:
    rnd = random.Random(seed)
    return [reach(SHUFFLES[how](rnd), order) for _ in range(trials)]


# --- output -----------------------------------------------------------------------------------

def division(p: int) -> str:
    return next(c for c, r in CATEGORIES.items() if p in r)


def main() -> None:
    asked = sys.argv[1:]
    if '--page' in asked:
        from .apl_world_page import pages
        from .system7_page import write_pages
        write_pages(Path(__file__).resolve().parent.parent / 'docs', pages())
        return
    if '--orders' in asked:
        for order in ORDERS:
            found = chance(40, order=order)
            print(f'{order:28} {reach(LARGER, order)}  shuffles at most:', {k: max(getattr(r, k) for r in found) for k in ('seated', 'plain', 'closed')})
        return
    if '--chance' in asked:
        print(reach(LARGER))
        for how in SHUFFLES:
            found = chance(200, how)
            for i, what in enumerate(Reach._fields):
                values = sorted(r[i] for r in found)
                print(f'{how:7} {what:8} {values[0]} to {values[-1]}, middle {values[len(values) // 2]}')
        rnd = random.Random(0)
        values = sorted(len(by_orbit(swapped(rnd), 8)) for _ in range(200))
        print(f'strict  orbits of System 8 {values[0]} to {values[-1]}, middle {values[len(values) // 2]}')
        orbit, lengths, pairs = {p: lowest(matula(term(gather(p, LINKED, many=8)))) for p in PATTERNS}, [len(g.patterns) for g in GROUPS], 0
        print(f'pairs in one sequence and one orbit {together(orbit, [g.patterns for g in GROUPS])}', end=', ')
        for _ in range(1000):
            rnd.shuffle(lengths)
            ends = list(accumulate(lengths, initial=1))
            pairs += together(orbit, [range(a, b) for a, b in zip(ends, ends[1:])])
        print(f'with the same lengths in another order {pairs / 1000:.0f} on average')
        return
    from .apl import CODES
    for p in map(int, asked) if asked else PATTERNS:
        m = seats()[p]
        print(f'{p:3} {title(p)}: {CODES[m][0]} {write(nest(choice(nine(p), m)))}')


if __name__ == '__main__':
    main()
