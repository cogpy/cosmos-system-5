"""Writes docs/FLIPS.md. Use python3 -m torch_nnn.flips --page."""

from .algebra import free_trees, kind, trees
from .flips import CYCLE, FISHERMAN, groups, movers, moves, renumbered, reordered, terms
from .interfaces import parse
from .matula import nth_prime

INTRO = '''# Turning a circle inside out

System 6 has 48 terms, and there are 11 free trees with the same number of points. This page shows why the 48 fall into 11 groups: the terms of a group turn into one another when circles are turned inside out. Campbell calls that a perceptual transposition.

![Term 4 becomes Term 2 when circle 3 turns, and Term 2 becomes Term 8 when circle 2 turns](figures/flip.svg)

## The move

Draw a term as circles and put the drawing on a sphere. Nothing on a sphere is outside. "Outside" is only the region you have chosen to stand in. Step across one circle and look back: what that circle held is now beside you, and everything that was beside you is inside it.

In Matula numbers, a circle holding a, with b beside it, is the number p(a) · b, where p(a) is the a-th prime. Turning the circle gives

> **p(a) · b → a · p(b)**

So Term 4 is 14 = 7 · 2 = p(4) · 2. Turning its circle 3 gives 4 · p(2) = 4 · 3 = 12, which is Term 2. Doing it again gives 14 back.

## Why the groups are the free trees

1. **The drawing is a tree.** n circles that do not cross cut a sphere into n + 1 regions. Take the regions as points and join two of them when a circle lies between. Every circle separates the sphere into two parts, so removing any line disconnects the points, and there are no loops: this is a tree with n lines.
2. **A term is that tree with one point chosen,** the region called outside. Forget the choice and what is left is a free tree.
3. **A flip moves the choice along one line** and changes nothing else.
4. **A tree is connected,** so flips can bring the outside to any region, and to nothing else. ∎

The argument holds for any number of circles. It has also been checked term by term for Systems 1 to <<CHECKED>>.

![The groups of Systems 4, 5 and 6 drawn as trees](figures/flip-groups.svg)

## What it explains

**How many groups there are.** Within a group, the terms joined by flips form a tree of their own, so it has one more term than it has flips. Taking all the groups together:

> groups = terms − flips

A flip between two different terms is a pair of different trees {a, b} with n + 1 points in all, which makes the count ½[T(x)² − T(x²)]. That is Otter's formula for free trees.

<<COUNTS>>

**Why open and closed terms always match.** A closed term stands at the end of a branch: only one circle borders its outside. Turn that circle and you are next to an end, which is an open term. Going back is turning a lone circle, 2 · b → p(b). It pairs every open term with one closed term, 20 with 20 in System 6. Bridges are the points next to no end.

**What a flip can never do.** It cannot change which circles border which regions. Two terms in different groups are different drawings, and no number of flips leads from one to the other.

## Campbell's perceptual transposition

In *A Fisherman's Guide* he describes the two modes of System 2 as a transposition of Center 2, which alternately contains Center 1 and then "turns around and faces" it. That is this flip. He names the centre that turns in other places too, so each can be checked:

<<STATED>>

In Systems 2 and 3 every one is a flip of exactly the centre he names. The two groups of System 3 are also his two sets: Terms 1 and 2 are the universal set, Terms 3 and 4 the particular one.

**In System 4 two of the six steps are flips and four are not.** The four lead to a different group, so something more has to happen. The least that will do it is to lift one centre out and put it back somewhere else. In each of the four, that centre can be either of a pair, 1 and 2 or 3 and 4. Where he says which centre is transposed, it is one of those. In his revised edition he remarks that the transpositions tend to pair C1 with C2 and C3 with C4, and this is that pairing found from the drawings alone.

How much that means:

- **His numbering is not an accident.** Number the centres of the six terms in any way at all, and all six steps come out paired in only 1 case out of <<ODDS>>.
- **The order of the cycle is not explained.** With his numbering, <<ORDERS>> of the 120 orders of the six terms do equally well, and 1 4 2 8 5 7 is one of them.

## A flip and the complement

The complement of the six-bit codes in the DNA 384 table reverses all six marks at once, and always pairs things in twos. Flip groups in System 6 have from 2 to 7 terms, so a flip is not the complement of a term.

It is the complement of what one centre holds. Give each centre a row of marks, one for every other centre, saying whether it is held. A flip leaves every row alone but one, and in that one it reverses every mark: the centre that turns lets go of what it held and holds everything it did not. [`FACES.md`](FACES.md) shows this on the simplex and the cube.

```bash
python3 -m torch_nnn.flips            # the counts and the transpositions
python3 tools/flips_figure.py         # redraw the figures
```
'''


def stated() -> str:
    rows = ['| System | Step | He says turns | Least that does it |', '|---:|---|---|---|']
    for t in FISHERMAN + CYCLE:
        found = movers(parse(t.before), parse(t.after))
        said = ' and '.join(map(str, t.named)) if t.named else 'not said'
        does = f'a flip of {t.named[0]}' if found == [()] else 'moving ' + ' or '.join(str(c) for c, in found)
        rows.append(f'| {t.system} | {t.change} | {said} | {does} |')
    return '\n'.join(rows)


def counts(last: int) -> str:
    rows = ['| System | Terms | Closed | Open | Bridges | Flips | Groups |', '|---:|---:|---:|---:|---:|---:|---:|']
    for n in range(2, last + 1):
        found = [kind(m) for m in terms(n)]
        between, gathered = len(moves(n)), len(groups(n))
        assert len(found) - between == gathered == free_trees(n + 1)[n + 1] and len(found) == trees(n + 1)[n + 1]
        rows.append(f'| {n} | {len(found)} | {found.count("closed")} | {found.count("open")} | {found.count("bridge")} '
                    f'| {between} | {gathered} |')
    return '\n'.join(rows)


def page(last: int = 8) -> str:
    assert nth_prime(4) == 7 and nth_prime(2) == 3
    paired, cases = renumbered()
    assert cases % paired == 0 and reordered()[1] == 120
    parts = {'CHECKED': last, 'COUNTS': counts(last), 'STATED': stated(), 'ODDS': f'{cases // paired:,}', 'ORDERS': reordered()[0]}
    text = INTRO
    for key, value in parts.items():
        text = text.replace(f'<<{key}>>', str(value))
    assert '<<' not in text
    return text
