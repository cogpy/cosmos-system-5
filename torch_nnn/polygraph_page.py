"""
Writes docs/POLYGRAPH.md, a page for each System in docs/polygraph, and docs/polygraph/data.js.

Use python3 -m torch_nnn.polygraph --page. What the pages say about the numbers is checked here.
"""

import json
from collections import Counter
from fractions import Fraction
from math import e as E
from math import factorial
from pathlib import Path
from typing import Dict, List, Sequence

from .algebra import kind
from .atlas import discs
from .flips import flips, terms
from .matula import nth_prime
from .polygraph import (
    LAST, Partition, balanced, called, down, gamma, grow, grow_partition, histories, inside, lowest, orbits, partition, partitions, plus, share, size, sort_of, spaces,
    weight,
)
from .system7_page import fill, write_pages as write_all

SYSTEMS = range(1, LAST + 1)


def percent(f: Fraction) -> str:
    """To three figures, and not as nothing when it is something."""
    x = float(f) * 100
    return f'{x:.3g}%' if x >= .001 or not x else 'under 0.001%'


def made(m: int) -> str:
    """A Matula number taken apart: p(k) is the k-th prime, and k is the term that fills the circle."""
    return ' x '.join(f'p({k})' for k in inside(m))


# --- what the numbers show --------------------------------------------------------------------

def counts() -> str:
    out = ['| System | Partitions | Terms | Orbits | Ways to grow |', '|---:|---:|---:|---:|---:|']
    for n in SYSTEMS:
        arrows = sum(len(grow(m)) for m in terms(n)) if n < LAST else 0
        out.append(f'| [{n}](polygraph/system{n}.md) | {len(partitions(n))} | {len(terms(n)):,} | {len(orbits(n))} | {f"{arrows:,}" if arrows else ""} |')
    total = [sum(len(f(n)) for n in SYSTEMS) for f in (partitions, terms, orbits)]
    return '\n'.join(out + [f'| **All** | **{total[0]}** | **{total[1]:,}** | **{total[2]}** | **{sum(len(grow(m)) for n in SYSTEMS[:-1] for m in terms(n)):,}** |'])


def kinds_table() -> str:
    out = ['| System | Closed: terms | histories | Open: terms | histories | Bridges: terms | histories |', '|---:|---:|---:|---:|---:|---:|---:|']
    for n in range(2, LAST + 1):
        number, of = Counter(kind(m) for m in terms(n)), Counter()
        for p, _ in partitions(n):
            of[sort_of(p).split('-')[-1]] += share(p)
        assert of['closed'] == Fraction(1, n) and (n < 6 or abs(float(of['open']) - (1 - 1 / E)) < .001)
        cells = ' | '.join(f'{percent(Fraction(number[k], len(terms(n))))} | {percent(of[k])}' for k in ('closed', 'open', 'bridge'))
        out.append(f'| {n} | {cells} |')
    return '\n'.join(out)


def bridges_table() -> str:
    """The kinds of bridge, each from the System it begins in."""
    sizes = range(2, LAST // 2 + 1)
    out = ['| System | ' + ' | '.join(f'{k}-bridges: terms | histories' for k in sizes) + ' |', '|---:|' + '---:|---:|' * len(sizes)]
    for n in range(4, LAST + 1):
        held: Dict[int, List[Partition]] = {k: [p for p, _ in partitions(n) if sort_of(p) == f'{k}-bridge'] for k in sizes}
        assert all(bool(ps) == (n >= 2 * k) for k, ps in held.items())
        number = dict(partitions(n))
        out.append(f'| {n} | ' + ' | '.join(f'{sum(len(number[p]) for p in ps)} | {percent(sum(map(share, ps), Fraction(0)))}' if ps else ' | ' for ps in held.values()) + ' |')
    return '\n'.join(out)


def likeliest() -> str:
    out = ['| System | Term | Name | Partition | Share of histories |', '|---:|---|---|---|---:|']
    for n in range(3, LAST + 1):
        best = max(histories(m) for m in terms(n))
        for m in sorted(m for m in terms(n) if histories(m) == best):
            out.append(f'| {n} | {called(m).code} | {called(m).name} | {plus(partition(m))} | {percent(weight(m))} |')
    return '\n'.join(out)


def system_4() -> str:
    """Campbell's nine terms by orbit, and what each orbit weighs."""
    out = ['| Orbit | Shape | His terms | Share of histories |', '|---:|---|---|---:|']
    for o in orbits(4):
        out.append(f"| {o.lowest} | {o.shape} | {', '.join(f'{called(m).code} {called(m).name} ({percent(weight(m))})' for m in o.members)} | {percent(Fraction(o.histories, 24))} |")
    return '\n'.join(out)


def not_balanced() -> List[int]:
    return [o.lowest for n in SYSTEMS for o in orbits(n) if not balanced(o.lowest)]


def facts() -> Dict[str, object]:
    every = [m for n in SYSTEMS for m in terms(n)]
    assert all(sum(all(x >= m for x in flips(m).values()) for m in o.members) == 1 for n in SYSTEMS for o in orbits(n))
    assert all(len(grow(m)) == spaces(m) for m in every if size(m) <= LAST)
    odd = not_balanced()
    small, large = [m for m in odd if size(m) < LAST], [m for m in odd if size(m) > LAST]
    assert sorted(small) == [3, 5, 7] and len(small) + len(large) == len(odd)
    same = Counter((partition(m), lowest(m)) for m in terms(LAST))
    mirrored = [m for m in every if m in flips(m).values()]
    assert all(any(m == k * nth_prime(k) for k in inside(m)) for m in mirrored)
    views = [(o, [m for m in o.members if balanced(m)]) for n in SYSTEMS for o in orbits(n)]
    assert all({gamma(m) for m in found} == {min(map(gamma, o.members))} for o, found in views)
    passed = sum(max(map(histories, o.members)) > max(map(histories, found)) for o, found in views)
    return {
        'COUNTS': counts(), 'KINDS': kinds_table(), 'BRIDGES': bridges_table(),
        'SETTLE': ', '.join(f'{100 * (E ** -sum(1 / i for i in range(1, k)) - E ** -sum(1 / i for i in range(1, k + 1))):.1f}%' for k in range(2, 6)), 'LIKELIEST': likeliest(), 'FOUR': system_4(),
        'ORBITS': sum(len(orbits(n)) for n in SYSTEMS), 'BALANCED': sum(len(orbits(n)) for n in SYSTEMS) - len(odd), 'LARGE': len(large),
        'PASSED': passed, 'FAR': max(len(down(m)) - 1 for m in every), 'ALONE': sum(v == 1 for v in same.values()), 'TEN': f'{len(terms(LAST)):,}', 'MOST': max(same.values()),
        'MIRRORED': ', '.join(str(len([m for m in mirrored if size(m) == n + 1])) for n in range(1, LAST + 1, 2))}


PAGE = '''# Systems 1 to 10 as one polygraph

How each System grows out of the one below, with the chance of every step. Partitions, terms and orbits are drawn together, so each term can be found by what it is made of and by what it can be turned into.

**To look at it, open `docs/polygraph/index.html`** in a browser. The same groups are written out for each System: <<LINKS>>.

A [polygraph](https://ncatlab.org/nlab/show/computad) has points, arrows between points, and faces that say when two paths of arrows come to the same.

## The points

Each System has three sorts, and each is a list that has been counted for other reasons.

- **Partitions** of n ([A000041](https://oeis.org/A000041)): the sizes of the outermost circles of a term, each with what is in it.
- **Terms** ([A000081](https://oeis.org/A000081)): the ways to nest n centres, which are the rooted trees with n + 1 nodes.
- **Orbits** ([A000055](https://oeis.org/A000055)): the free trees with n + 1 nodes. All terms that [flips](FLIPS.md) can turn into one another are one orbit.

<<COUNTS>>

## The arrows

**Growing leads from a System to the next.** Put one more circle, with nothing in it, into any of the n + 1 spaces of a term, each as likely as the next. An order of putting the circles in is a *history*. There are n! of them, and a term is as likely as the share of histories that lead to it. That share is (n + 1) / (γσ), where γ multiplies the sizes of all subtrees and σ is the number of symmetries. It is the weight a tree has in a B-series.

The ways to grow are as many as the rooted trees with one node marked ([A000107](https://oeis.org/A000107)): two spaces of a term that are really different never make the same term.

**Flipping stays in a System.** To turn a circle with k centres in it, itself included, multiplies the number of histories by k / (n + 1 - k). For T8, with four centres in its one circle, that is 4 to 1. So the odds of a flip can be read from the partition.

**Filling links a partition to the smaller Systems.** A circle of size k holds k - 1 centres, and they are arranged as one of the terms of System k - 1. A Matula number says this outright: 529 is p(9) x p(9), and 9 is T3, so 10T3-1-3-2-4-2-7 is the partition 5 + 5 with T3 in both circles. Given the sizes, every circle is filled on its own, by the chances of the smaller System.

## The faces

- **Two circles put in different spaces can go in either order.** Any history of a term can be changed into any other of its histories by such swaps alone.
- **Growing and then taking the partition is the same as taking the partition and then growing.** So the partitions grow by themselves: a new circle stands alone with the chance 1 / (n + 1), and goes into one of the circles of size k with the chance k / (n + 1) for each. The share of a partition is then the share of all permutations of n things whose cycles have those lengths.
- **The same holds for orbits**, which also grow by themselves.

**A circle can also go on a wall,** half in and half out. Then it is a door between the two terms it makes by going in or coming out. So the terms that grow from one term are joined up, as its spaces are by its walls. [`CROSSINGS.md`](CROSSINGS.md) follows these doors, which join all the terms of a System, and compares them with what Campbell calls coalesced.

All of this is checked exactly, with fractions, for every term of the ten Systems.

## What it shows

**1. Closed terms are many but hard to come by.** From System 2 on there are as many closed terms as open ones. Yet the closed ones together have only 1 / n of the histories, and the open ones soon have 63%, which is 1 - 1/e. That is the chance that someone gets their own hat back when hats are handed out at random: an open term is one with a circle on its own, just as such a permutation leaves something in its place.

<<KINDS>>

**2. Bridges come in kinds, and a new one begins in every second System.** A bridge is called by its smallest circle: 7 + 3 is a 3-bridge. Two circles of k first fit in System 2k, so 2-bridges begin at 2 + 2 in System 4, 3-bridges at 3 + 3 in System 6, 4-bridges at 4 + 4 in System 8 and 5-bridges at 5 + 5 in System 10. The first of a kind has 1 / (2k²) of the histories.

One more circle does one of three things to a bridge. It leaves it in its kind, or moves it to the next, when the only smallest circle gets larger, or stands alone and makes the term open. No kind is skipped. In larger and larger Systems the shares settle, for the 2-, 3-, 4- and 5-bridges, at <<SETTLE>>.

<<BRIDGES>>

The codes show the same. Every place for Form beyond the first three was first needed where a kind begins: 4 by 3 + 3, 5 and 6 by 4 + 4, and 7 by 5 + 5. Only 5 was needed by another at the same time, 2 + 2 + 2 + 2.

**3. Every orbit has one lowest number.** Every flip makes the Matula number larger or smaller, unless it gives the term back. In each of the <<ORBITS>> orbits just one term is lower than all its flips, so going down always ends at the same place, after <<FAR>> flips at most. In <<BALANCED>> of them that is the balanced view, in which no circle has more than half of everything in it. The others are one in System 2 and two in System 3, which are too small for it, and <<LARGE>> in System 10. So the number is a fair measure of how lopsided a view is. This is found by looking, not proved, and may fail further on. An orbit is called by its lowest number here.

**4. The balanced view is the likeliest single place to look from.** That follows from the odds of a flip: turning out a circle with more than half of everything in it always gains histories. But places that are alike add up to one term, and in <<PASSED>> orbits such a term has more histories than the balanced one. The first is in System 4. T3, two pairs side by side, has 3, and T5, which looks out from inside either pair, has 4.

**5. A term is nearly settled by its partition and its orbit.** In System 10, <<ALONE>> of the <<TEN>> terms are the only one with their partition in their orbit, and no more than <<MOST>> share both.

**6. Places 1 and 3 in the codes are one step.** To put Form round everything is to put it on its own and then turn it inside out. That is why there are as many closed terms as open ones.

**7. Some terms are their own flip.** They are k x p(k): a circle beside exactly what it holds. Only odd Systems have them: <<MIRRORED>> in Systems 1, 3, 5, 7 and 9, as many as there are ways to fill one circle with half of everything.

**8. Campbell's System 4** falls into a chain, a spider and a star. T2, Idea Creation, is the likeliest of his terms.

<<FOUR>>

**9. The likeliest terms** have one circle of each size, or nearly.

<<LIKELIEST>>

## What it changed in the names

Campbell named the terms of Systems 1 to 4 and some of System 5, and those names stay. The others are this project's.

- **Names.** In Systems 6 to 10 a name said where each centre was, one at a time, and a System 10 name had seven parts. Grouped by partition, it is plain which of these belong to one circle. So steps of one kind in a row are said once, and a centre is said together with what it is round. "Held in a Role, Held in Thought, Held in the Senses, Held in Emotion, Facing Routines, Routines Filled by Form" is now "Held from a Role to Emotion, Facing Routines Round Form". No two terms of a System have the same name.
- **Descriptions.** Each term is now also said by its partition, by the smaller term in each of its circles, by its orbit, and by how many histories lead to it.

## What is certain and what is not

The points, the arrows, the faces and the numbers are certain: they need only the nestings. That circles are put in at random is a choice, the plainest one there is, and not a claim about how anything comes to be. Nor does Campbell say so. What a name or a centre means is a reading, as on the other pages.

## Making it again

```bash
python3 -m torch_nnn.polygraph                # the counts and the weights
python3 -m torch_nnn.polygraph 5+5 529 T8     # a partition, a Matula number or a code
python3 -m torch_nnn.polygraph --page         # this page, docs/polygraph/system1.md to system10.md, and data.js
```
'''

SYSTEM = '''# System <<N>> by partition and orbit

<<TERMS>> in <<PARTITIONS>> and <<ORBITS>>. See [the polygraph](../POLYGRAPH.md) for what the columns mean.

Under each partition the terms of one orbit are together. The Matula number is taken apart beside it: p(k) is the k-th prime, and k is the number of the term that fills the circle. An orbit is called by its lowest number.

<<GROUPS>>

## The orbits

| Orbit | Shape | Terms | Histories | From the lowest number up |
|---:|---|---:|---:|---|
<<ROWS>>
'''


def some(n: int, one: str) -> str:
    return f"{n:,} {one}{'' if n == 1 else 's'}"


def group(n: int, p: Partition, held: Sequence[int]) -> str:
    of = share(p)
    assert sum(map(weight, held)) == of
    what = sort_of(p)
    out = [f'### {plus(p)}', '', f'{what[0].upper()}{what[1:]}. {some(len(held), "term")} in {some(len({lowest(m) for m in held}), "orbit")}. '
           f'1 in {of.denominator:,} histories{"" if of.denominator < 10 else f", or {percent(of)}"}.', '',
           '| Matula | | Code | Name | Orbit | Histories |', '|---:|---|---|---|---:|---:|']
    return '\n'.join(out + [f'| {m} | {made(m)} | {called(m).code} | {called(m).name} | {lowest(m)} | {histories(m):,} |' for m in held])


def system(n: int) -> str:
    rows = [f"| {o.lowest} | {o.shape} | {len(o.members)} | {percent(Fraction(o.histories, factorial(n)))} | {', '.join(called(m).code for m in o.members)} |"
            for o in orbits(n)]
    return fill(SYSTEM, {
        'N': n, 'TERMS': some(len(terms(n)), 'term'), 'PARTITIONS': some(len(partitions(n)), 'partition'), 'ORBITS': some(len(orbits(n)), 'orbit'),
        'GROUPS': '\n\n'.join(group(n, p, held) for p, held in partitions(n)), 'ROWS': '\n'.join(rows)})


def pages() -> Dict[str, str]:
    links = [f'[{n}](polygraph/system{n}.md)' for n in SYSTEMS]
    return {'POLYGRAPH.md': fill(PAGE, {'LINKS': f"{', '.join(links[:-1])} and {links[-1]}", **facts()}),
            **{f'polygraph/system{n}.md': system(n) for n in SYSTEMS}}


# --- for the page that draws it ---------------------------------------------------------------

def data() -> str:
    """
    One line for each System, partition, orbit and term. A term comes with its number, code, name,
    partition, orbit, histories, the terms it grows to with the spaces that do so, and its circles.
    Partitions, orbits and terms are given by their place in the lists of their System.
    """
    order = {n: [m for _, held in partitions(n) for m in held] for n in SYSTEMS}
    at = {m: i for n in SYSTEMS for i, m in enumerate(order[n])}
    part_at = {p: i for n in SYSTEMS for i, (p, _) in enumerate(partitions(n))}
    orbit_at = {o.lowest: i for n in SYSTEMS for i, o in enumerate(orbits(n))}

    def line(x: object) -> str:
        return json.dumps(x, ensure_ascii=False, separators=(',', ':'))

    def lines(items: Sequence[object]) -> str:
        return '[\n' + ',\n'.join(map(line, items)) + '\n]'
    out = ['// Systems 1 to 10 as a polygraph. Written by python3 -m torch_nnn.polygraph --page. What the fields are is in polygraph_page.py.', 'window.POLYGRAPH = []']
    for n in SYSTEMS:
        parts = [[p, sum(map(histories, held)), [[part_at[q], ways] for q, ways in sorted(grow_partition(p).items(), reverse=True)] if n < LAST else []]
                 for p, held in partitions(n)]
        free = []
        for o in orbits(n):
            to: Counter = Counter()
            for x, ways in grow(o.lowest).items() if n < LAST else []:
                to[orbit_at[lowest(x)]] += ways
            free.append([o.lowest, o.shape, o.histories, sorted(to.items())])
        rows = [[m, called(m).code, called(m).name, part_at[partition(m)], orbit_at[lowest(m)], histories(m),
                 sorted([at[x], ways] for x, ways in grow(m).items()) if n < LAST else [], discs(called(m).term)] for m in order[n]]
        out.append(f'window.POLYGRAPH[{n}] = {{all: {factorial(n)}, parts: {lines(parts)}, orbits: {lines(free)}, terms: {lines(rows)}}}')
    return '\n'.join(out) + '\n'


def write_pages(docs: Path) -> None:
    write_all(docs, {**pages(), 'polygraph/data.js': data()})
