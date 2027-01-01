"""Writes docs/ARCHETYPES.md and docs/archetypes/. Use python3 -m torch_nnn.archetypes --page."""

from collections import Counter, defaultdict
from math import factorial
from typing import Dict, List, Tuple

from .algebra import kind
from .apl import GROUPS, term
from .archetypes import LAYERS, WORDS, head, name, patterns, steps
from .city import how_many
from .flips import terms
from .interfaces import matula, write
from .polygraph import partition
from .system7_page import fill
from .system7_terms import Entry
from .system9_terms import ENTRIES
from .world_axis import label

INTRO = '''# Names from the myths for the terms of System 9

A term is a rooted tree, and [the world axis](WORLD_AXIS.md) reads it as what stands on the ground: trees, pillars and ladders, with a light at every top. This page gives each of the 719 terms of System 9 a name in those images. The name says the whole shape, so a term can be drawn again from its name alone, and no two have the same one. The same rule names the terms of the other Systems, and the [atlas](atlas/index.html) finds any of Systems 4 to 10 by its image.

![The images, and some terms made of them](figures/archetypes.svg)

## Particular and universal

Ask of a term whether one centre holds all the others.

- **Particular:** none does. Several things stand side by side. There are <<PARTICULAR>> of these, [all listed here](archetypes/particular.md).
- **Universal:** one does, and perhaps another inside it does too. That is a mountain under everything, with a step for each. There are <<UNIVERSAL>>, [all listed here](archetypes/universal.md).

**<<NEW>> are wholly new to System 9.** The other <<SEED>> particular terms have a Seed in their name, and each is one of the <<SEED>> terms of System 8 with one more centre beside it. The <<UNIVERSAL>> universal ones are the same terms with one more centre round them. What is left can't be made from System 8 in either way: nothing holds everything, and nothing stands empty.

The universal ones lie in layers, by how many steps the mountain has:

<<LAYERS>>

**Each layer is a smaller System.** Take the mountain away and what stood on it is a particular term of the System that many steps down. So only particular terms need a name of their own, and a universal term has the name of what stands on top.

## The images

<<WORDS>>

The numbers are of the motifs in van der Sluijs's *Traditional Cosmology* that an image comes from. Where there is none, the image is this project's. The same light is a Seed on the ground and is not mentioned on a tip.

## What heads what

A [code](SYSTEM9_TERMS.md#the-codes) says where each centre from (5) on is put, and 1 is round everything. **Change the last number that is not 1 to a 1, and a term becomes the one that heads it.** For example:

<<CHAIN>>

Going on like this always leads up, and it ends at the nine families, the codes with only 1s. They are the nine terms of System 4, each held by five more centres.

- Every particular term has a head. The <<PARTICULAR>> are under <<HEADS>> of the <<UNIVERSAL>> universal terms, from one to <<MOST>> under each.
- The other <<IDLE>> head no particular term. All of them are on a mountain of one step.

## Equal ladders

Rub out one centre of a term and a term of the System below is left. Most terms give several different ones. In each of Systems 3 to 10 the terms that always give the same one are **ladders of equal length, side by side**. So there are as many as the number of centres has divisors. Nine has three:

<<EQUAL>>

## A city and a world

The new centre of System 8 is Civic Knowledge, the shared world that people build. The new centre of System 9 is Creative Knowledge, the making that goes on. So the 286 terms can be read as the patterns of a city, as architecture, and the 719 as those of a world that is always being created. That is a reading of the names of the centres.

![Every term of System 8, with its two forms in System 9 on either side, and the 147 bridges below](figures/city-and-world.svg)

The two numbers have a measure in common, 11 x 13 = 143:

<<MEASURE>>

So the five of System 9 is two and two and one. Everything in System 8 is there twice, once with a centre round it and once with a centre beside it, and each time it brings its two. The bridges, which are new, bring the one and the 4 that are left over.

**The city has two equal halves.** Its closed terms and its open ones are both System 7 over again, 115 each. Of its 56 bridges, 28 have a pair side by side with the rest, which is a centre that holds one empty centre, and 28 have none. So 143 is the closed terms with the first 28, and 143 the open terms with the others:

<<HALVES>>

Below System 8 the first half is the larger, and above it the second. System 8 is where they are equal, and the only System with bridges where they are, up to System 30.

**The bridges are three times 49.** 147 is 3 x 7 x 7. Alexander's language has three divisions, and the last of them, Construction, has the 49 patterns from 205 to 253. They are the patterns for making a building, and the new centre of System 9 is the making. So the part that is new in System 9 is as large as Construction three times over. 49 is also the number in Tim Winton's Pattern Dynamics, one source and 48 patterns.

719 is also 720 - 1, and 720 is 1 x 2 x 3 x 4 x 5 x 6. The 120-cell, the four-dimensional relative of the dodecahedron, has that many pentagons. A full shell with one place left open is a good image of what lets a thing move, as in a sliding puzzle. The [doors](CROSSINGS.md) do follow such a rule: only an empty circle can go through a wall, and two circles that cross are stuck when no region of them is empty.

How far this goes:

- **Two becomes five because of how fast the Systems grow.** System 8 has <<BEFORE>> times as many terms as System 7, and System 9 has <<AFTER>> times as many as System 8. Two and a half lies between.
- **143 measures no other of the ten Systems.** System 7 has 115 terms, and System 10 has 12 x 143 + 126.
- **Nothing found divides the bridges into three 49s.** The picture sets them in three squares, and the colours run across the squares. By the sizes of what stands side by side there is no way to do it. Of Systems 4 to 30, only System 9 has a number of bridges that 49 divides.
- **Construction is no more like a bridge than the rest.** In [Alexander's sequences as terms](APL_TERMS.md), <<MAKING>> of the 49 patterns of Construction are in a sequence that is a bridge, and <<PLACES>> of the other 204.
- **Nothing in the terms makes 720 and leaves one out,** as far as has been found. So the link with the 120-cell is a likeness of numbers, and the open place is an image, not a result.

## What this does not show

- **It is not Campbell's division.** In System 4 he calls Terms 9, 6 and 3 universal. By shape, Terms 9, 8, 7 and 6 have a centre round everything and the other five do not. Carried through the families, his division would make <<HIS>> terms of System 9 universal and <<HISPART>> particular.
- **The names say shapes, not meanings.** What each centre stands for is in [the names and relations](SYSTEM9_TERMS.md) of the terms.
- **The motifs do not pair off with the terms.** Van der Sluijs has 466 motifs, near the <<PARTICULAR>>. They are in 28 groups, if his last two volumes count as one each, and one layer here has 28 terms. That may be chance: most of his motifs say what is on the column or what becomes of it, which a shape cannot.

## Source

The motifs are from M. A. van der Sluijs, *Traditional Cosmology: The Global Mythology of Cosmic Creation and Destruction*, All-Round Publications, 2011 and 2018. [`WORLD_AXIS.md`](WORLD_AXIS.md#source) has the details. The names are in this project's words, and he has no part in them.

```bash
python3 -m torch_nnn.archetypes 9T4-2-4-3-2-4     # the name of a term, and what it is under
python3 -m torch_nnn.archetypes Three Crescents   # the term with a name, or all that have the words
python3 -m torch_nnn.archetypes --page            # write these pages again
python3 tools/archetypes_figure.py                # redraw the images
python3 -m torch_nnn.city                         # the halves of each System
python3 tools/city_figure.py                      # redraw the city and the world
```
'''

PARTICULAR = '''# The <<COUNT>> particular terms of System 9

Nothing holds all the rest: several things stand side by side. [How the names work](../ARCHETYPES.md).

They are grouped by partition, the number of centres in each thing that stands on the ground. The motifs are those of [the world axis](../WORLD_AXIS.md) that the shape shows, by number. The last column is [the universal term over it](universal.md).

<<PARTS>>

<<TABLES>>
'''

UNIVERSAL = '''# The <<COUNT>> universal terms of System 9

One centre or more holds everything: a mountain with a step for each. [How the names work](../ARCHETYPES.md).

The fourth column has [the particular terms](particular.md) under each. The last is the universal term over it, and the nine families have none.

<<TABLES>>
'''


def _nine() -> Dict[str, int]:
    return {e.code: matula(e.term) for e in ENTRIES}


def _layers() -> str:
    found = Counter(steps(m)[0] for m in _nine().values())
    out = ['| Steps | Terms | | On top is a particular term of |', '|---:|---:|---|---|']
    for k, n in sorted(found.items()):
        # nine steps is the axis alone, with nothing on top
        below = '–' if k == 0 else 'nothing: this is the axis itself' if k == 9 else f'System {9 - k}'
        out.append(f"| {k} | {n} | {LAYERS[k] if k < 5 else 'of the nine families'} | {below} |")
    return '\n'.join(out)


def _words() -> str:
    out = ['| Image | What it is | Motifs |', '|---|---|---|']
    for w in WORDS:
        if w.shape:
            first = w.said.split()[0]
            out.append(f"| {'Mountain of Two Steps' if first == 'Mountain' else first} | {w.shape} | {w.motifs or '–'} |")
    return '\n'.join(out)


def _chain(code: str) -> str:
    nine, out = _nine(), ['| Code | Name | Steps |', '|---|---|---:|']
    while code:
        out.append(f'| {code} | {name(nine[code])} | {steps(nine[code])[0]} |')
        code = head(code) or ''
    return '\n'.join(out)


def _measure() -> str:
    of = Counter(kind(m) for m in _nine().values())
    parts = [('System 8', len(terms(8)), 2, 0), ('System 9', len(terms(9)), 5, 4), ('closed: a centre round a term of System 8', of['closed'], 2, 0),
             ('open: a centre beside a term of System 8', of['open'], 2, 0), ('bridges', of['bridge'], 1, 4)]
    assert all(many == times * 143 + more for _, many, times, more in parts) and sum(x[1] for x in parts[2:]) == parts[1][1] == factorial(6) - 1
    assert len(terms(10)) == 12 * 143 + 126 and len(terms(7)) == 115
    return '\n'.join(['| | Terms | |', '|---|---:|---|'] + [f"| {what} | {many} | {times} x 143{f' + {more}' if more else ''} |" for what, many, times, more in parts])


def _halves() -> str:
    rows = [(n, *how_many(n)) for n in range(6, 11)]
    return '\n'.join(['| System | Closed, and bridges with a pair | Open, and bridges without |', '|---:|---:|---:|'] + [f'| {n} | {one} | {other} |' for n, one, other in rows])


def _construction() -> Tuple[int, int]:
    """How many patterns of Construction are in a sequence that is a bridge, and how many others."""
    held = Counter(g.category == 'Construction' for g in GROUPS if kind(matula(term(g.patterns))) == 'bridge' for _ in g.patterns)
    return held[True], held[False]


def _equal() -> str:
    nine = _nine()
    return '\n'.join(f'- {name(nine[code])}, {code}' for code in ('9T9-1-1-1-1-1', '9T5-2-2-3-2-2', '9T1-3-3-3-3-3'))


def _particular() -> str:
    groups: Dict[tuple, List[Entry]] = defaultdict(list)
    for e in ENTRIES:
        if steps(matula(e.term))[0] == 0:
            groups[partition(matula(e.term))].append(e)
    order = sorted(groups, key=lambda p: (len(p), [-x for x in p]))

    def title(p: tuple) -> str:
        return '+'.join(map(str, p))
    parts = ', '.join(f"[{title(p)}](#{title(p).replace('+', '')}) {len(groups[p])}" for p in order)
    tables = []
    for p in order:
        rows = [f"| **{name(matula(e.term))}** | {e.code} | `{write(e.term)}` | {label(matula(e.term))} | {head(e.code)} |" for e in groups[p]]
        tables.append('\n'.join([f'## {title(p)}', '', '| Name | Code | Nesting | Motifs | Under |', '|---|---|---|---|---|', *rows]))
    return fill(PARTICULAR, {'COUNT': sum(map(len, groups.values())), 'PARTS': parts, 'TABLES': '\n\n'.join(tables)})


def _universal() -> str:
    nine, under, tables, count = _nine(), patterns(), [], 0
    for k in sorted({steps(m)[0] for m in nine.values()} - {0}):
        these = [e for e in ENTRIES if steps(nine[e.code])[0] == k]
        count += len(these)
        what = LAYERS[k].capitalize() if k < 5 else 'Of the nine families'
        rows = [f"| **{name(nine[e.code])}** | {e.code} | `{write(e.term)}` | {'; '.join(name(nine[c]) for c in under.get(e.code, [])) or '–'} | {head(e.code) or '–'} |" for e in these]
        tables.append('\n'.join([f"## {k} step{'s' * (k > 1)}", '', f'{what}: {len(these)}.', '',
                                 '| Name | Code | Nesting | Particular terms under it | Under |', '|---|---|---|---|---|', *rows]))
    return fill(UNIVERSAL, {'COUNT': count, 'TABLES': '\n\n'.join(tables)})


def pages() -> Dict[str, str]:
    """Each page by its path in docs."""
    nine, under = _nine(), patterns()
    held = Counter(steps(m)[0] > 0 for m in nine.values())
    idle = [c for c, m in nine.items() if steps(m)[0] and c not in under]
    assert all(steps(nine[c])[0] == 1 for c in idle)
    bridges = sum(kind(m) == 'bridge' for m in nine.values())
    his = sum(e.function in (3, 6, 9) for e in ENTRIES)
    return {
        'ARCHETYPES.md': fill(INTRO, {
            'PARTICULAR': held[False], 'UNIVERSAL': held[True], 'NEW': bridges, 'SEED': held[False] - bridges, 'LAYERS': _layers(), 'WORDS': _words(), 'CHAIN': _chain('9T4-2-4-3-2-4'),
            'HEADS': len(under), 'MOST': {4: 'four'}[max(map(len, under.values()))], 'IDLE': len(idle), 'EQUAL': _equal(), 'MEASURE': _measure(), 'HALVES': _halves(),
            'MAKING': _construction()[0], 'PLACES': _construction()[1],
            'BEFORE': f'{len(terms(8)) / len(terms(7)):.2f}', 'AFTER': f'{len(terms(9)) / len(terms(8)):.2f}',
            'HIS': his, 'HISPART': len(nine) - his}),
        'archetypes/particular.md': _particular(),
        'archetypes/universal.md': _universal()}
