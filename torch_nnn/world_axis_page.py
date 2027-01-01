"""Writes docs/WORLD_AXIS.md. Use python3 -m torch_nnn.world_axis --page."""

from .faces import CODES
from .flips import terms
from .interfaces import matula
from .system9_terms import ENTRIES
from .world_axis import MOTIFS, branches, every, layers, shown, upside_down

INTRO = '''# System 9 and the world axis

In the myths of many peoples a tree, a mountain or a pillar joins the earth and the sky. Marinus Anthony van der Sluijs has gathered these myths in *Traditional Cosmology: The Global Mythology of Cosmic Creation and Destruction* and numbered what recurs in them: 466 motifs, most about this axis, which he calls the column.

A term is a rooted tree. So it can be read as such a column, and some of the motifs can be read off it.

![System 9 terms drawn as columns on the ground](figures/world-axis.svg)

## How a term is read

| In the myths | In a term |
|---|---|
| the ground | what is outside everything |
| a column | an outermost centre, with all that is inside it |
| a summit | an innermost centre |
| a layer, one of the numbered heavens (motif 188) | one centre inside another |

Up is inward. That is a choice, and Campbell gives a reason for it: he puts light in the innermost centres and darkness outside everything. Read this way every column has a light at its top, which is motif 86, a radiant entity at the summit of the column.

## The motifs

Only a motif about the shape of the column can be looked for in a term. The titles are his, some of them shortened. The shape is this project's reading of the title.

<<MOTIFS>>

<<NONE>> of the 719 show none of them. <<ONCE>> of these are single columns that fork just once, either partway up or into a number no title mentions, and the other <<MANY>> have five or six columns. A term can show several. The [family pages](SYSTEM9_TERMS.md) give them for every term.

The other motifs, over 400, are not about shape. They say who sits on the column, what travels along it, or how it is broken. A term does not say those things.

## The two ends

Two terms of System 9 stand at the far ends, and both have a number that recurs in the myths:

- **9T9-1-1-1-1-1** is the only solitary column. It has nine layers, one heaven above another.
- **9T1-3-3-3-3-3** has no layers to speak of. It is nine sectors of the ground, side by side.

## The inverted tree

Motif 262 is a tree with its crown in the ground. For a term with a single column this is exact: put one of its summits into the ground, and the old ground becomes a summit. It takes one [flip](FLIPS.md) for each layer on the way.

- Turned over again, about the summit that was the ground, the first term comes back.
- <<CLOSED>> terms of System 9 have a single column. <<SELF>> of them can be turned over into themselves, and <<ALWAYS>> look the same whichever summit goes into the ground.
- With two or more columns the ground is not an end of the tree, so nothing can be turned over in this way.

## Names

[`ARCHETYPES.md`](ARCHETYPES.md) gives every term of System 9 a name in these images, such as Three Crescents or Three Pillars, on a Mountain of Three Steps.

## What this does not show

- **The numbers do not match.** There are 466 motifs and 719 terms, and the one is not a list of the other.
- **The shapes are not special to System 9.** All but two of these motifs are there by System 5 or before. The table gives the first System with each. What is new at nine is only the nine layers and the nine sectors.
- **The beginning is suggestive, and no more.** His sequence opens with nothing (1) and a solitary deity (2). Later come the separation of the sky and the earth (39), a triple cosmos (42) and a quadruple cosmos (44). Those could be Systems 0 to 4, in order. But they are five picked from the first 69 with the answer in mind.

## Source

M. A. van der Sluijs, *Traditional Cosmology: The Global Mythology of Cosmic Creation and Destruction*, All-Round Publications: volumes 1 to 4, 2011, and 5 and 6, 2018. The numbers and titles are from the [table of contents](http://www.mythopedia.info/traditionalcosmology-contents.pdf) at mythopedia.info. A second edition is dated 2026, and its numbers were not checked. Only the numbers and a few titles are used here. He has no part in this reading.

```bash
python3 -m torch_nnn.world_axis                  # the motifs and how many terms show each
python3 -m torch_nnn.world_axis 9T6-1-1-1-1-1    # what one term shows
python3 -m torch_nnn.world_axis 257              # the terms that show one motif
python3 tools/axis_figure.py                     # redraw the figure
```
'''


def motifs() -> str:
    nine = [matula(e.term) for e in ENTRIES]
    out = ['| Motif | Title | Looked for as | First in System | Terms of System 9 |', '|---:|---|---|---:|---:|']
    for x in MOTIFS:
        first = next(n for n in range(1, 10) if any(x.shows(m) for m in terms(n)))
        out.append(f'| {x.number} | {x.title} | {x.shape} | {first} | {sum(map(x.shows, nine))} |')
    return '\n'.join(out)


def page() -> str:
    nine = [matula(e.term) for e in ENTRIES]
    single = [m for m in nine if len(branches(m)) == 1]
    bare = [m for m in nine if not shown(m)]
    assert [CODES[m] for m in nine if layers(m) == 9] == ['9T9-1-1-1-1-1'] and CODES[2 ** 9] == '9T1-3-3-3-3-3'
    once = [m for m in bare if len(branches(m)) == 1]
    assert all(sum(len(branches(c)) > 1 for c in every(m)) == 1 for m in once)
    assert all(len(branches(m)) in (1, 5, 6) for m in bare)
    late = [x.number for x in MOTIFS if not any(x.shows(m) for n in range(1, 7) for m in terms(n))]
    assert late == [244, 246]
    text = INTRO
    for key, value in {'MOTIFS': motifs(), 'NONE': len(bare), 'ONCE': len(once), 'MANY': len(bare) - len(once), 'CLOSED': len(single), 'SELF': sum(m in upside_down(m) for m in single),
                       'ALWAYS': sum(upside_down(m) == [m] for m in single)}.items():
        text = text.replace(f'<<{key}>>', str(value))
    assert '<<' not in text
    return text
