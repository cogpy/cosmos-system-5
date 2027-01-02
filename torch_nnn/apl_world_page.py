"""Writes docs/APL_WORLD.md and docs/apl_world/. Use python3 -m torch_nnn.apl_world --page."""

from collections import Counter
from typing import Dict, List, Tuple

from .algebra import kind
from .apl import CATEGORIES, CODES, GROUPS, LARGER, holders, nest, term, title
from .apl_world import LINKED, ORDERS, PATTERNS, by_orbit, choice, division, gather, left, nearest, nestings, nine, reach, seats, settled, together
from .archetypes import name
from .flips import terms
from .interfaces import matula, write
from .polygraph import lowest, orbits
from .system7_page import fill
from .world_axis import branches

KINDS = ('closed', 'open', 'bridge')

# Smallest, middle and largest of 200 shuffles each: python3 -m torch_nnn.apl_world --chance
CHANCE: Dict[str, Dict[str, Tuple[int, int, int]]] = {
    'loose': {'plain': (105, 121, 137), 'closed': (16, 26, 37), 'open': (192, 207, 220), 'bridge': (11, 20, 33),
              'any_way': (475, 610, 692), 'seated': (204, 224, 246), 'moved': (128, 166, 210)},
    'strict': {'plain': (125, 139, 152), 'closed': (22, 34, 41), 'open': (184, 196, 211), 'bridge': (12, 23, 34),
               'any_way': (611, 668, 703), 'seated': (220, 237, 249), 'moved': (113, 149, 180)}}

# The most that any of 40 strict shuffles reached, for each way to choose the eight: python3 -m torch_nnn.apl_world --orders
ORDER_CHANCE: Dict[str, Tuple[int, int, int]] = {     # seated, plain, closed
    'nearest number': (249, 152, 41), 'nearest number, later first': (251, 153, 40), 'larger patterns first': (202, 149, 29),
    'smaller patterns first': (212, 149, 129), 'most links in common': (253, 189, 76), 'farthest number': (208, 137, 69)}

# The fewest and the most orbits of System 8 that 200 strict shuffles reached: python3 -m torch_nnn.apl_world --chance
ORBIT_CHANCE = (33, 43)

INTRO = '''# Alexander's 253 patterns among the 719 terms of System 9

[`APL_TERMS.md`](APL_TERMS.md) makes a term of each of Alexander's 36 sequences. Here each single pattern gets one. It is taken with the eight nearest to it, and the nine together are nine centres, which is a term of System 9.

![Every term of System 8 with its two forms in System 9, and the bridges. The 253 that belong to a pattern are in colour, and the others are pale](figures/apl-world.svg)

The picture is laid out like [the city inside the world](ARCHETYPES.md#a-city-and-a-world). Open the file by itself and hover over a square to see which pattern it is.

## How a pattern gets its term

1. **Nine patterns.** The pattern, then those it is linked to, nearest in number first. <<FEW>> patterns have fewer than eight links, and for them it goes on to what those are linked to.
2. **One inside another.** As with the sequences, each of the nine goes inside one of the others that it helps to complete, if there is one.

Inside the **nearest** of them is the plain reading. Then the 253 patterns make <<PLAIN>> different terms, and many share one. But most patterns help to complete several of the other eight, and Alexander's links allow any of them. Using that freedom, **every pattern can have a term that no other pattern has**, and 719 - 253 = 466 are left over.

It takes very little: <<KEEP>> patterns keep the plain reading, <<ONE>> have one of their nine moved, and <<MORE>> has two. Together that is <<MOVED>> moves, and no way of giving each pattern its own term needs fewer.

| | Towns | Buildings | Construction | All patterns | Left over | Terms |
|---|---:|---:|---:|---:|---:|---:|
<<KINDS>>

[All 253 patterns with their terms](apl_world/patterns.md), and [the 466 that are left](apl_world/left.md). The [atlas](atlas/index.html) finds a term by the title of its pattern.

## Is it more than chance?

With this way of choosing the eight, yes. Take the same number of links and shuffle them, 200 times in each of two ways. In the strict way, links trade their larger ends with others close by, so every pattern keeps how many it helps to complete and how many help it. In the loose way, each pattern only keeps how many it helps to complete, at the distances that links have.

| | Alexander | Strict shuffle | Loose shuffle |
|---|---:|---:|---:|
<<CHANCE>>

Each shuffle is given as its lowest, middle and highest.

- **No shuffled language could seat all its patterns.** The best seated <<SEATED>> of 253.
- **His nines gather under one pattern** far more often: <<CLOSED>> are closed, and no shuffle had more than <<MOSTCLOSED>>. A pattern and its neighbours tend to be parts of the same larger thing.
- **The bridges are as many as chance gives.** So is the number of terms that could be reached by any nesting at all.

**Other ways to choose the eight** change part of this. When several patterns are equally many links away, something has to say which come first. Here it is the nearest number. These are six ways, with the most that any of 40 strict shuffles reached under each:

| Who comes first | Seated | Shuffles at most | Closed | Shuffles at most |
|---|---:|---:|---:|---:|
<<ORDERS>>

- **Nines that gather under one pattern are more than chance in all six.** That is the firm result.
- **A seat for every pattern is less firm.** All 253 have one in three of the six, and at least <<WORST>> in the others. With the most links in common first, a shuffled language can seat everyone too.

## In the city: 36 and 11 are 47

System 8 has 286 terms in 47 orbits. Alexander has 253 patterns in 36 sequences. So 33 terms and 11 orbits remain, and 11 is how many orbits System 6 has. Both are uneven: a sequence has <<SEQSIZES>> patterns, and an orbit <<ORBSIZES>> terms.

- **A sequence is not an orbit.** The 36 largest orbits have room for only <<ROOM>> patterns, and <<LONG>> sequences are longer than any orbit. Nor do sequences lean that way. Take each pattern with its nearest seven, which is a term of System 8. Then <<TOGETHER>> pairs of patterns share both a sequence and an orbit. Cutting the patterns into runs of the same lengths in another order gives 45 on average, so the real cuts do no better.
- **His patterns do gather in part of the orbits, and unevenly.** In the plain reading they reach <<REACHED>> of the 47, close to 36. One orbit has <<MOST>> of them, and <<ONCE>> have only one. But that is what links like his give: shuffled, they reach <<ORBITCHANCE>> orbits.
- **The city is a little too small for his language.** With the same freedom as above, <<CITYSEATED>> of the 253 can have a term of System 8 to themselves, and <<STANDING>> are left standing. In System 9, the world, there is a seat for everyone.

## The number 466

466 is 2 x 233. It lies halfway between 462, which is 11 x 42, and 470, which is 2 x 235. The first has a reason. 253 is 11 x 23, and 719 is 11 x 65 with 4 left over, so what remains is 11 x 42 with the same 4. 11 and 23 are how many orbits Systems 6 and 7 have. The second has none that has been found: 235 is how many orbits System 10 has. As a group of terms, the 466 are only what this seating leaves.

## What no pattern can reach

With every nesting the links allow, the patterns reach <<ANY>> of the 719, and all 147 bridges are among them. These <<NEVER>> are out of reach of every pattern:

<<OUT>>

All but one have at least <<SIDE>> empty centres side by side, which takes that many patterns with no link among them. Nine that are gathered by their links seldom have so few. The one is nine patterns in a single line.

## What this does not show

- **The eight are a choice.** Another rule gives other nines, and other terms.
- **The best seating is not the only one.** <<ALWAYS>> terms are taken in every seating with <<MOVED>> moves, and <<FREE>> are left over in every one. The other <<LOOSE>> can change places.
- **It is about shape alone.** A pattern has its term because of how its neighbours are linked. What the term is called in Campbell's Systems, or in the images of the myths, says nothing about the pattern.
- **Construction does not belong to the bridges.** <<MAKING>> of its 49 patterns have a bridge, and <<PLACES>> of the other 204.

## Source

*A Pattern Language* (Christopher Alexander, Sara Ishikawa, Murray Silverstein and others, Oxford University Press, 1977). Only its numbers, titles and links are used. [`APL_TERMS.md`](APL_TERMS.md#source) says where they were read. The images in the names are explained in [`ARCHETYPES.md`](ARCHETYPES.md).

```bash
python3 -m torch_nnn.apl_world 127         # the term of a pattern
python3 -m torch_nnn.apl_world --chance    # the shuffles
python3 -m torch_nnn.apl_world --orders    # other ways to choose the eight
python3 -m torch_nnn.apl_world --page      # write these pages again
python3 tools/apl_world_figure.py          # redraw the picture
```
'''

EACH = '''# The term of each pattern

A pattern with the eight nearest to it, as a term of System 9 that no other pattern has. [How it is done](../APL_WORLD.md).

A number is written just before the bracket that closes it, so `((2)1)` is pattern 1 holding pattern 2. "Moved" are the patterns that are not inside the nearest one they help to complete.

<<TABLES>>
'''

REST = '''# The 466 terms that are left

The terms of System 9 that no pattern has when each of the 253 has one of its own. [How it is done](../APL_WORLD.md). The <<NEVER>> marked * cannot be reached by any pattern.

<<LISTS>>
'''


def _share(found: Counter, many: int) -> str:
    return ' | '.join([*(str(found[c]) for c in CATEGORIES), str(sum(found.values())), str(many - sum(found.values())), str(many)])


def _kinds() -> str:
    found = {k: Counter(division(p) for p, m in seats().items() if kind(m) == k) for k in KINDS}
    whole = Counter(map(kind, terms(9)))
    called = {'closed': 'Closed: one round all the rest', 'open': 'Open: one alone and empty', 'bridge': 'Bridge: several, and each holds something'}
    return '\n'.join([*(f'| {called[k]} | {_share(found[k], whole[k])} |' for k in KINDS), f'| All | {_share(sum(found.values(), Counter()), len(terms(9)))} |'])


def _chance() -> str:
    real = reach(LARGER)
    said = {'seated': 'Patterns that can have a term of their own at once', 'plain': 'Different terms, each inside its nearest', 'closed': 'of the 253, closed',
            'open': 'of the 253, open', 'bridge': 'of the 253, bridges', 'any_way': 'Different terms with any nesting'}
    return '\n'.join(f"| {words} | {getattr(real, k)} | {' / '.join(map(str, CHANCE['strict'][k]))} | {' / '.join(map(str, CHANCE['loose'][k]))} |" for k, words in said.items())


def _out() -> List[int]:
    return sorted(set(terms(9)) - set().union(*(nestings(nine(p)) for p in PATTERNS)))


def _side_by_side(m: int) -> int:
    """The most empty centres in one space."""
    held = branches(m)
    return max([held.count(1), *(_side_by_side(k) for k in held if k > 1)])


def _moved(p: int) -> List[int]:
    held = holders(nine(p))
    return [k for k, q in choice(nine(p), seats()[p]).items() if held[k] and q != max(held[k])]


def _tables() -> str:
    out = []
    for c, r in CATEGORIES.items():
        out += [f'## {c}', '', '| | Pattern | With its nearest eight | Term | In images | Moved |', '|---:|---|---|---|---|---|']
        for p in r:
            m = seats()[p]
            out.append(f"| {p} | {title(p)} | `{write(nest(choice(nine(p), m)))}` | {CODES[m][0]} | {name(m)} | {', '.join(map(str, _moved(p)))} |")
        out.append('')
    return '\n'.join(out).rstrip()


def _lists() -> str:
    never, out = set(_out()), []
    for k, words in zip(KINDS, ('Closed', 'Open', 'Bridges')):
        of = sorted((CODES[m][0], name(m), m) for m in left() if kind(m) == k)
        out += [f'## {words}: {len(of)}', '', *(f"- {code} {image}{' *' if m in never else ''}" for code, image, m in of), '']
    return '\n'.join(out).rstrip()


def pages() -> Dict[str, str]:
    """Each page by its path in docs."""
    real, moved, out = reach(LARGER), Counter(len(_moved(p)) for p in PATTERNS), _out()
    always, free = settled()
    making = Counter(division(p) == 'Construction' for p, m in seats().items() if kind(m) == 'bridge')
    direct = sum(len({q for q in nine(p) if p in LARGER[q] or q in LARGER[p]}) == 8 for p in PATTERNS)
    assert set(moved) == {0, 1, 2} and moved[2] == 1 and real.seated == 253
    side = sorted(map(_side_by_side, out))
    assert [name(m) for m in out if _side_by_side(m) == side[0]] == ['Ladder of Nine'] and 719 == 11 * 65 + 4 and 253 == 11 * 23
    orders = {k: reach(LARGER, k) for k in ORDERS}
    assert sum(r.seated == 253 for r in orders.values()) == 3 and all(r.closed > ORDER_CHANCE[k][2] for k, r in orders.items())
    city, lie = reach(LARGER, many=8), by_orbit(LARGER, 8)
    sizes, runs = sorted((len(x.members) for x in orbits(8)), reverse=True), [len(g.patterns) for g in GROUPS]
    assert (len(sizes), sum(sizes), len(runs), sum(runs)) == (47, 286, 36, 253) and len(orbits(6)) == 11
    orbit = {p: lowest(matula(term(gather(p, LINKED, many=8)))) for p in PATTERNS}
    return {
        'APL_WORLD.md': fill(INTRO, {
            'FEW': 253 - direct, 'PLAIN': len({nearest(p) for p in PATTERNS}), 'KEEP': moved[0], 'ONE': moved[1], 'MORE': 'one', 'MOVED': real.moved,
            'KINDS': _kinds(), 'CHANCE': _chance(), 'SEATED': max(c['seated'][2] for c in CHANCE.values()), 'CLOSED': real.closed,
            'MOSTCLOSED': max(c['closed'][2] for c in CHANCE.values()), 'ANY': real.any_way, 'NEVER': len(out), 'SIDE': side[1], 'WORST': min(r.seated for r in orders.values()),
            'ORDERS': '\n'.join(f'| {k} | {r.seated} | {ORDER_CHANCE[k][0]} | {r.closed} | {ORDER_CHANCE[k][2]} |' for k, r in orders.items()),
            'SEQSIZES': f'{min(runs)} to {max(runs)}', 'ORBSIZES': f'{sizes[-1]} to {sizes[0]}', 'ROOM': sum(sizes[:36]), 'LONG': {4: 'four'}[sum(r > sizes[0] for r in runs)],
            'TOGETHER': together(orbit, [g.patterns for g in GROUPS]), 'REACHED': len(lie), 'MOST': max(lie.values()), 'ONCE': sum(v == 1 for v in lie.values()),
            'ORBITCHANCE': '{} to {}'.format(*ORBIT_CHANCE), 'CITYSEATED': city.seated, 'STANDING': {4: 'four'}[253 - city.seated],
            'OUT': '\n'.join(f'- {CODES[m][0]} {name(m)}' for m in sorted(out, key=lambda m: CODES[m][0])),
            'ALWAYS': len(always), 'FREE': len(free), 'LOOSE': len(terms(9)) - len(always) - len(free), 'MAKING': making[True], 'PLACES': making[False]}),
        'apl_world/patterns.md': fill(EACH, {'TABLES': _tables()}),
        'apl_world/left.md': fill(REST, {'NEVER': len(out), 'LISTS': _lists()})}
