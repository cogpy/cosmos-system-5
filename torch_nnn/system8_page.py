"""Writes docs/SYSTEM8_TERMS.md. Use python3 -m torch_nnn.system8_terms --page."""

from .faces import held, ties
from .flips import terms
from .interfaces import NAMES, matula, write
from .system7_page import definitions, fill, kinds, places, table
from .system7_terms import ENTRIES as SYSTEM_7
from .system7_terms import carry_on
from .system8_terms import ENTRIES, PLACE

INTRO = '''# The 286 terms of System 8

Every way of nesting eight centres, carried on from [the 115 terms of System 7](SYSTEM7_TERMS.md): a code, a definition by [the faces of the simplex](FACES.md), the System 7 terms it is made from, and the terms one [flip](FLIPS.md) away.

**What is certain and what is not.** The list is certain: <<TOTAL>> nestings, of which <<KINDS>>. (Campbell's books give 296 terms for System 8. The count of nestings is 286.) The faces and the flips are certain too. The numbers on the centres are carried on from System 7, and with them the codes and the words. The drawings and relations are not written out here, but can be made for any term, see below.

## The centres

<<CENTRES>>

The new centre breaks out at 2 and pushes the others down, as at every step.

**Virtual Knowledge divides in two.** It came in with System 7 as a new type, the knowledge of what could be. Knowledge itself came in with System 4 and divided in System 5, and Campbell's pattern recurs every third System. He describes Systems 2, 5 and 8 alike, as a complementary pair: of identities, of enneagrams, and of enneagrams whose terms are enneagrams. The pair proposed here is:

- **Civic (2)**, the new one: the world people would make together, which none of them holds alone. A city is the plain example.
- **Role (3)**, what is left of Virtual once that stands apart: the part one would play in it.

"Virtual" would no longer tell them apart, just as "Conscious" would not in System 6. Both names are this project's, and nothing but the wording depends on them. To change them, change `NAMES[8]` in `torch_nnn/interfaces.py` and write this page again.

## The codes

A code is the System 7 term that is left when Form(8) is taken away, with one more number for where (8) is.

<<PLACES>>

The first four are the rule of Systems 6 and 7. By themselves they reach <<FOUR>>. **The last two are new.** They are 2 and 4 over again, inside and beside, but in a branch that Routines is not in. They are tried last, so they only fill what is missing:

<<NEW>>

With them the rule also reaches all 719 terms of [System 9](SYSTEM9_TERMS.md). It is not the last word: for System 10 it gives 1,841 of 1,842.

### What the four have in common

All four split evenly: one into four pairs, and three into halves of four. In those three the halves hold the same centres:

| One half | The other half |
|---|---|
| Host Idea, Civic, Role, **Form** | Conceptual, Somatic, Emotional, **Routines** |

Up to System 7, Form that is inside anything but the whole is there with Routines. Here Form leaves Routines and joins the half that is all idea and virtual knowledge. It reads like a body in a virtual world, facing the person who senses, feels and acts. That is a reading of the names. What is certain is only that these are the terms the older rule cannot reach.

## Eight smaller terms on the faces

Rub out any one centre and a System 7 term is left on the opposite face. No two of the 286 have the same System 7 terms on their eight faces, even without counting how often each appears. Counting vertices, edges and faces alone leaves <<TIES>> of them sharing their counts with another.

## The table

The Matula number is the number of the tree. The columns v to x count the centres that hold a vertex, an edge, a face and so on, up to the whole.

<<TABLE>>

## What each centre holds

<<DEFINITIONS>>

## Writing it again

```bash
python3 -m torch_nnn.system8_terms --page
python3 -m torch_nnn.system8_terms 8T3-3-3-2-5                # one term
python3 -m torch_nnn.interfaces '((1)2)((4)3)((8)5)((7)6)'    # what it relates
python3 tools/term_diagrams.py '((1)2)((4)3)((8)5)((7)6)'     # its drawing, as SVG
```
'''


def centre_names() -> str:
    systems = range(4, 9)
    out = ['| Centre | ' + ' | '.join(f'System {n}' for n in systems) + ' |', '|---:|' + '---|' * len(systems)]
    for c in NAMES[8]:
        cells = [NAMES[n].get(c, '') for n in systems]
        out.append(f'| {c} | ' + ' | '.join(f'**{x}**' if c == 2 else x for x in cells) + ' |')
    return '\n'.join(out)


def new_terms() -> str:
    found = [e for e in ENTRIES if e.where > 4]
    halves = [sorted(sorted(f) for f in held(e.term).values() if len(f) == 4) for e in found if len(e.term) == 2]
    assert len(found) == 4 and halves == [[[1, 2, 3, 8], [4, 5, 6, 7]]] * 3
    out = ['| Code | Nesting | Splits |', '|---|---|---|']
    return '\n'.join(out + [f"| {e.code} | `{write(e.term)}` | {'+'.join(str(len(held(e.term)[c.n])) for c in e.term)} |" for e in found])


def page() -> str:
    old = carry_on([(e.code, e.term) for e in SYSTEM_7])
    assert {matula(e.term) for e in ENTRIES} == set(terms(8)) and [e.code for e in ENTRIES[:len(old)]] == [f'8{b[1:]}-{w}' for b, w, _ in old]
    return fill(INTRO, {
        'TOTAL': len(ENTRIES), 'KINDS': kinds(ENTRIES), 'CENTRES': centre_names(), 'PLACES': places(ENTRIES, PLACE, 8),
        'FOUR': f'{len(old)} of {len(ENTRIES)}', 'NEW': new_terms(), 'TIES': sum(map(len, ties([e.term for e in ENTRIES]))),
        'TABLE': table(ENTRIES, 8), 'DEFINITIONS': definitions(ENTRIES)})
