"""Writes docs/CROSSINGS.md. Use python3 -m torch_nnn.crossings --page."""

from collections import Counter

from .crossings import arrangements, depth, doors, one_pair, pairs, walls
from .faces import TERMS
from .flips import terms
from .interfaces import matula
from .polygraph import LAST, called
from .system7_page import fill

PAGE = '''# Circles that cross

[The polygraph](POLYGRAPH.md) grows a term by putting one more circle in one of its spaces. This page also lets it go on a wall, half in and half out. That gives the polygraph what it lacked: steps from one term to another of the same System that move a single circle.

![A wall is a door, the doors of System 4, and what grows from one term](figures/crossings.svg)

## A wall is a door

Put an empty circle across a wall. Pull it out and there is one term. Push it in and there is another. So every wall of a term of System n is a door between two terms of System n + 1.

- **What grows from a term has the shape of the term.** A term of System n has n + 1 spaces and n walls. Each space grows a term, and each wall joins the two on either side of it. So the new terms are joined up in a tree, as the spaces are. When alike spaces and alike walls are counted once, there is still exactly one space more than there are walls.
- **No two walls make the same door.** The doors of Systems 2 to 10 number <<DOORS>>. That is [A000243](https://oeis.org/A000243), the trees with two marked nodes.
- **Every term can be reached from every other** by doors alone, within its System.
- **Each door nests one more pair.** Of the n(n − 1)/2 pairs of centres in a term, some are nested and the rest are not. A circle that goes in through a wall makes one more of them nested, and one that comes out makes one less.

## The nine terms of System 4

They have nine doors and lie in a line, from nothing nested to everything nested:

<<FOUR>>

The line splits twice. T5 and T6 are two ways from T4 to T8, and make the only ring. **T3 is a blind end:** the only way out of it is the way in. Apart from T9, where everything is nested already, it is the only term of System 4 with no way further in.

## Coalesced centres

Two circles that cross have three regions: a side of each, and what they share. There is a way out for each region that is empty. When they share nothing they can come apart. When one side is empty, that circle can go into the other.

Two centres that share a space can face each other in three ways. Campbell names the first and the last. In his System 4 each goes with one number of ways in:

<<PAIRS>>

- **Coalesced as one:** neither holds anything, so either can go into the other. Campbell says of such centres that they are "mutually perceived as one, but are two".
- **Facing:** one holds something and the other does not, so only the empty one can go in. The word is this project's.
- **Partly coalesced:** both hold something. They can cross and come apart again, and nothing else. This is the blind end, T3.

<<FROM>> of the nine doors start from such a pair. The other three start from a triad, three centres that face one another: <<TRIADS>>.

His pairs are those of [the rule for how centres face each other](SYSTEM7_TERMS.md), and the three ways go with the three counts in every System. That is this project's choice: T3 is Campbell's only example of two that are partly coalesced, and both of its centres are equally deep. Here any two that both hold something count as such, because that is what leaves them no way in.

## How many ways there are to cross

| System | Terms | Doors | Just one pair crosses | Any separate pairs | Clusters of three too |
|---:|---:|---:|---:|---:|---:|
<<COUNTS>>

A door is the simplest crossing: one pair, and one of the two is empty. With five circles there is for the first time a pair with something in all three regions. It has no way out until something in it moves.

The last three columns are counted by R. J. Mathar in [Topologically Distinct Sets of Non-intersecting Circles in the Plane](https://arxiv.org/abs/1603.00077). His printed table for clusters of three has 252, 1019, 4127 and so on from five circles up. That is lower than his own recurrence, which gives the numbers here. [topcyc81](https://github.com/Cosmic-Construction/topcyc81) lists every arrangement of up to six circles and agrees with them.

## What is certain and what is not

- **Certain:** the doors, the counts, and that they join every System. They need only the nestings.
- **A reading:** that coalesced centres are circles that cross. Campbell says they share one inside and one outside. He draws them apart in the passive view, and joined by an arrow in the active one. He does not draw them crossing.
- **A reading:** that his terms turn into one another through the doors. His own order of the terms is another one.

```bash
python3 -m torch_nnn.crossings            # the counts
python3 -m torch_nnn.crossings T4 T3      # the doors of a term, and how its pairs can cross
python3 -m torch_nnn.crossings --page     # write this page again
python3 tools/crossings_figure.py         # redraw the figure
```
'''


def four() -> str:
    out = ['| Pairs nested | Term | In | Out |', '|---:|---|---|---|']
    for m in sorted(terms(4), key=lambda m: (depth(m), called(m).code)):
        to = {way: ', '.join(called(x).code for x, goes_in in doors(m) if goes_in is way) or '–' for way in (True, False)}
        out.append(f'| {depth(m)} | {called(m).code} {called(m).name} | {to[True]} | {to[False]} |')
    return '\n'.join(out)


def his_pairs() -> str:
    out = ['| How they face | Ways in | His terms |', '|---|---:|---|']
    found = {}
    for k in range(1, 10):
        for p in pairs(TERMS[f'T{k}'][0]):
            found.setdefault((p.called, p.ways), []).append(f"T{k}: {p.members[0]} and {p.members[1]}{' to ' + called(p.leads[0]).code if p.leads else ''}")
    assert sorted(found) == [('coalesced', 2), ('facing', 1), ('partly coalesced', 0)]
    return '\n'.join(out + [f"| {words} | {ways} | {'; '.join(where)} |" for (words, ways), where in sorted(found.items(), key=lambda x: -x[0][1])])


def page() -> str:
    every = [pair for m in terms(3) for pair in walls(m)]
    by_pair = {(matula(TERMS[f'T{k}'][0]), x) for k in range(1, 10) for p in pairs(TERMS[f'T{k}'][0]) for x in p.leads}
    others = sorted('–'.join(sorted(called(x).code for x in pair)) for pair in every if pair not in by_pair)
    assert len(every) == 9 and len(others) == 3 and Counter(sum(goes_in for _, goes_in in doors(m)) for m in terms(4))[0] == 2
    many = [sum(len(walls(m)) for m in terms(n)) for n in range(1, LAST)]
    rows = [f'| {n} | {arrangements(n, 1):,} | {many[n - 2]:,} | {one_pair(n):,} | {arrangements(n, 2):,} | {arrangements(n, 3):,} |' for n in range(2, LAST + 1)]
    return fill(PAGE, {
        'DOORS': f"{', '.join(f'{x:,}' for x in many[:-1])} and {many[-1]:,}", 'FOUR': four(), 'PAIRS': his_pairs(),
        'FROM': {6: 'Six'}[len(by_pair)], 'TRIADS': f"{', '.join(others[:-1])} and {others[-1]}", 'COUNTS': '\n'.join(rows)})
