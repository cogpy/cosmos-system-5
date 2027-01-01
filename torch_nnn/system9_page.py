"""Writes docs/SYSTEM9_TERMS.md and four pages for each family in docs/system9. Use python3 -m torch_nnn.system9_terms --page."""

from collections import Counter
from typing import Dict, Sequence

from .algebra import kind
from .faces import held, ties
from .flips import terms
from .interfaces import NAMES, matula, write
from .system5_terms import FUNCTION
from .system7_page import NOTATION, definitions, describe, fill, kinds, places, table
from .system7_terms import Entry, title
from .system9_terms import ENTRIES, PLACE
from .world_axis import label

INTRO = '''# The 719 terms of System 9

Every way of nesting nine centres, carried on from [the 286 terms of System 8](SYSTEM8_TERMS.md): a code, a definition by [the faces of the simplex](FACES.md), the System 8 terms it is made from, and the terms one [flip](FLIPS.md) away. There are too many for one page, so each family has its own, and three more with the drawings.

<<FAMILIES>>

A family has the name of the System 4 term its codes begin with.

**What is certain and what is not.** The list is certain: <<TOTAL>> nestings, of which <<KINDS>>. So are the faces and the flips. The numbers on the centres are carried on from System 8, and with them the codes and the words.

**The drawings and relations** of every term are on the pages behind the numbers in the table above: for each family its closed terms, its open ones and its bridges. They follow [the rule of System 7](SYSTEM7_TERMS.md) for how centres that share a space face each other. So nine make three triads. Only one term has nine in one space, 9T1-3-3-3-3-3.

## The centres

<<CENTRES>>

The new centre breaks out at 2 and pushes the others down, as at every step.

**Virtual Knowledge divides in three,** as Knowledge did in System 6. Campbell describes Systems 3, 6 and 9 alike, as a primary activity: first of its own terms, then of enneagrams, then of enneagrams of enneagrams. In System 6 the new centre was Conceptual, the kind of knowledge that stands back from sensing and feeling. Here it stands back from the world we would make and the part one would play in it:

- **Creative (2)**, the new one: the making itself, which brings worlds and parts about and goes on doing so.
- **Civic (3)** and **Role (4)** keep their names from System 8.

"The creative process" is Campbell's name for the whole cycle. Giving it to this centre is this project's proposal. Nothing but the wording depends on it. To change it, change `NAMES[9]` in `torch_nnn/interfaces.py` and write these pages again.

This closes the second group of three. [System 10](SYSTEM10_TERMS.md) begins the next with a new type, Archetypal Knowledge.

## The codes

A code is the System 8 term that is left when Form(9) is taken away, with one more number for where (9) is.

<<PLACES>>

This is the rule of System 8 with nothing added, and it reaches every term. The last two places are needed for three terms:

<<NEW>>

In the two that split 4+5, Form is with Host Idea, Creative and Civic. Role is now on the other side, with the kinds of knowledge that think, sense and feel. In System 8 it was with Form. As there, that is a reading of the names.

## Nine smaller terms on the faces

Rub out any one centre and a System 8 term is left on the opposite face. No two of the 719 have the same System 8 terms on their nine faces, even without counting how often each appears. Counting vertices, edges and faces alone leaves <<TIES>> of them sharing their counts with another.

## As a world tree

A term is a rooted tree, so it can be read as a column that joins the earth and the sky. [`WORLD_AXIS.md`](WORLD_AXIS.md) does that with numbered motifs from creation myths, and the family pages give the motifs of every term. [`ARCHETYPES.md`](ARCHETYPES.md) names every term in the same images.

## Writing it again

```bash
python3 -m torch_nnn.system9_terms --page
python3 -m torch_nnn.system9_terms 9T3-1-3-3-2-5              # one term
python3 tools/term_diagrams.py 9                             # all the drawings
```
'''

FAMILY = '''# System 9: the <<NAME>> family

<<COUNT>> of [the 719 terms of System 9](../SYSTEM9_TERMS.md), those whose codes begin with 9T<<NUMBER>>.

The drawings of these terms, how their centres face each other and what they relate are on three more pages: <<LINKS>>.

## The table

The Matula number is the number of the tree. The columns v to z count the centres that hold a vertex, an edge, a face and so on, up to the whole. The last column has the numbers of the [world-axis motifs](../WORLD_AXIS.md) the term shows.

<<TABLE>>

## What each centre holds

<<DEFINITIONS>>
'''


DRAWN = '''# System 9: the <<NAME>> family, <<WHICH>>

<<COUNT>> of [the <<OF>> terms of this family](T<<NUMBER>>.md), each with a passive and an active drawing and what it relates. <<WHAT>>

<<NOTATION>> A name is the System 4 term, then where Conceptual Knowledge(5), Somatic Knowledge(6), Emotional Knowledge(7), Routines(8) and Form(9) are. Campbell drew none of these.

<<TERMS>>
'''

WHICH = {'closed': ('closed terms', 'A closed term has one centre round all the others. Here it is always Form(9).'),
         'open': ('open terms', 'An open term has a centre that stands alone, with nothing in it and nothing round it.'),
         'bridge': ('bridges', 'A bridge is neither closed nor open: it has more than one part, and each part holds something.')}


def centre_names() -> str:
    systems = range(4, 10)
    out = ['| Centre | ' + ' | '.join(f'System {n}' for n in systems) + ' |', '|---:|' + '---|' * len(systems)]
    for c in NAMES[9]:
        cells = [NAMES[n].get(c, '') for n in systems]
        out.append(f'| {c} | ' + ' | '.join(f'**{x}**' if c == 2 else x for x in cells) + ' |')
    return '\n'.join(out)


def families() -> str:
    out = ['| Family | Codes | Terms | Closed | Open | Bridges |', '|---|---|---:|---:|---:|---:|']
    for k in range(9, 0, -1):
        found = Counter(kind(matula(e.term)) for e in ENTRIES if e.function == k)
        out.append(f'| [{FUNCTION[k]}](system9/T{k}.md) | 9T{k} | {sum(found.values())} | '
                   + ' | '.join(f'[{found[which]}](system9/T{k}-{which}.md)' for which in WHICH) + ' |')
    return '\n'.join(out)


def new_terms() -> str:
    found = [e for e in ENTRIES if e.where > 4]
    assert all(held(e.term)[3] == {1, 2, 3, 9} for e in found if len(e.term) == 2) and len(found) == 3
    out = ['| Code | Nesting | Splits |', '|---|---|---|']
    return '\n'.join(out + [f"| {e.code} | `{write(e.term)}` | {'+'.join(str(n) for n in sorted(len(held(e.term)[c.n]) for c in e.term))} |" for e in found])


def links(k: int, found: Sequence[Entry]) -> str:
    count = Counter(kind(matula(e.term)) for e in found)
    each = [f'[{count[which]} {words}](T{k}-{which}.md)' for which, (words, _) in WHICH.items()]
    return f"{', '.join(each[:-1])} and {each[-1]}"


def pages() -> Dict[str, str]:
    """Each page by its path in docs."""
    assert {matula(e.term) for e in ENTRIES} == set(terms(9))
    out = {'SYSTEM9_TERMS.md': fill(INTRO, {
        'FAMILIES': families(), 'TOTAL': len(ENTRIES), 'KINDS': kinds(ENTRIES), 'CENTRES': centre_names(),
        'PLACES': places(ENTRIES, PLACE, 9), 'NEW': new_terms(), 'TIES': sum(map(len, ties([e.term for e in ENTRIES])))})}
    for k in range(9, 0, -1):
        found = [e for e in ENTRIES if e.function == k]
        out[f'system9/T{k}.md'] = fill(FAMILY, {
            'NAME': FUNCTION[k], 'COUNT': len(found), 'NUMBER': k, 'LINKS': links(k, found), 'TABLE': table(found, 9, 'World axis', label),
            'DEFINITIONS': definitions(found)})
        for which, (words, what) in WHICH.items():
            these = [e for e in found if kind(matula(e.term)) == which]
            assert which != 'closed' or all([c.n for c in e.term] == [9] for e in these)
            out[f'system9/T{k}-{which}.md'] = fill(DRAWN, {
                'NAME': FUNCTION[k], 'WHICH': words, 'COUNT': len(these), 'OF': len(found), 'NUMBER': k, 'WHAT': what, 'NOTATION': NOTATION,
                'TERMS': '\n'.join(describe(e, title(e), PLACE[e.where]) for e in these).rstrip()})
    return out
