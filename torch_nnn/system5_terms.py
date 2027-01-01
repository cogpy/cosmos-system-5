"""
The 20 terms of System 5: codes, names, nesting and what each centre does.

    python3 -m torch_nnn.system5_terms              # every term, as Markdown
    python3 -m torch_nnn.system5_terms 5T1-2        # one term
    python3 -m torch_nnn.system5_terms --page       # docs/SYSTEM5_TERMS.md

Campbell codes his System 5 terms T9-1, T1-1, T1-2 and T1-3 and does not explain the
numbers. Read here as T<k>-<place>:

    k       the System 4 term that is left when Form(5) is taken away
    place   where Form(5) is
              1   round everything
              2   inside Routines(4)
              3   apart

For the three terms he both drew and coded, (5) is the only centre whose removal leaves
Terms 9, 1 and 1. In his titles too T1-1 and T1-2 are both Term 1, "Perception of the
Field, Responsive Capacity". His fourth drawing, five apart, has no code; here it is T1-3.

Nine terms round, eight apart and three inside make 20, each nesting once if the numbers
are ignored. The places left out would repeat one: Term 2 with (5) apart has the nesting
of T1-2, for instance.
"""

import sys
from typing import Dict, List, NamedTuple

from .interfaces import Centre, Term, Words, parse, regenerative, write

# System 4 in the expressive mode, from Campbell's figures.
SYSTEM_4: Dict[int, str] = {
    9: '((((1)2)3)4)', 8: '(((4)3)(1)2)', 7: '(((3)(4)2)1)', 6: '((1)(2)(3)4)', 5: '(((1)2)3)(4)',
    4: '((1)(2)3)(4)', 3: '((4)3)((1)2)', 2: '((4)3)(1)(2)', 1: '(1)(2)(3)(4)'}

FUNCTION: Dict[int, str] = {
    1: 'Perception of Need', 2: 'Idea Creation', 3: 'Idea Transference', 4: 'Organized Input', 5: 'Physical Action',
    6: 'Corporeal Body', 7: 'Quantized Memory', 8: 'Balanced Response', 9: 'Universal Hierarchy'}

PLACE = {1: 'round everything', 2: 'inside Routines(4)', 3: 'apart'}


def place(k: int, where: int) -> Term:
    """System 4's Term k with Form(5) added round it, inside (4), or apart."""
    term = parse(SYSTEM_4[k])
    if where == 1:
        return (Centre(5, term),)
    if where == 3:
        return term + (Centre(5),)

    def put(t: Term) -> Term:
        return tuple(Centre(c.n, put(c.inside) + ((Centre(5),) if c.n == 4 else ())) for c in t)
    return put(term)


def without(term: Term, n: int) -> Term:
    """The term with centre n taken away; what was in it stays."""
    out: Term = ()
    for c in term:
        inner = without(c.inside, n)
        out += inner if c.n == n else (Centre(c.n, inner),)
    return out


class Entry(NamedTuple):
    code: str
    function: int       # the System 4 term
    where: int          # 1 round, 2 inside (4), 3 apart
    name: str
    nesting_by: str     # Campbell, or rule
    name_by: str        # Campbell, draft, file, or proposed
    draft: str          # the code in the draft, an earlier enumeration
    term: Term


# (term, place): name, where the nesting is from, where the name is from, code in the draft
NAMES = {
    (9, 1): ('Primary Universal Term, Universal Hierarchy', 'Campbell', 'Campbell', 'T9O'),
    (8, 1): ('Balanced Response Across Emotional Knowledge', 'rule', 'proposed', 'T8O'),
    (7, 1): ('Quantized Memory of Emotional Routines', 'rule', 'proposed', 'T7O'),
    (6, 1): ('Corporeal Body, Mind and Emotion Within Routines', 'rule', 'proposed', 'T6O'),
    (5, 1): ('Physical Action, Host Intention Fueled by Emotion', 'rule', 'proposed', 'T5O'),
    (4, 1): ('Organized Input, Emotional Sense of Routines', 'rule', 'proposed', 'T4O'),
    (3, 1): ('Idea Transference Between Conscious and Emotional Knowledge', 'rule', 'proposed', 'T3O'),
    (2, 1): ('Idea Creation from an Emotional Routine', 'rule', 'proposed', 'T2O'),
    (1, 1): ('The Field of Perception As A Social Market Place', 'Campbell', 'Campbell', 'T1O'),
    (1, 2): ('Virtual Assessment of Need, Sympathetic Perception of Response Capacity', 'Campbell', 'Campbell', 'T2S'),
    (4, 2): ('Goal Transfer, Organized Input Drawing on Physical Resources', 'rule', 'draft', 'T0S'),
    (5, 2): ('Discretion Transfer, Physical Action Drawing on Physical Resources', 'rule', 'draft', 'T0O'),
    (1, 3): ('Virtual Intuitive Vision', 'Campbell', 'file', 'T1S'),
    (3, 3): ('Idea Transference, Held Against Form', 'rule', 'proposed', 'T3S'),
    (4, 3): ('Organized Input, Shared Between Routine and Form', 'rule', 'proposed', 'T4S'),
    (5, 3): ('Physical Action, Intention Reaching Form', 'rule', 'proposed', 'T5S'),
    (6, 3): ('Corporeal Body, Answered by Form', 'rule', 'proposed', 'T6S'),
    (7, 3): ('Quantized Memory, Called Up by Form', 'rule', 'proposed', 'T7S'),
    (8, 3): ('Balanced Response, Answered by Form', 'rule', 'proposed', 'T8S'),
    (9, 3): ('Universal Hierarchy, Answered by Form', 'rule', 'proposed', 'T9S'),
}

ENTRIES: List[Entry] = [Entry(f'5T{k}-{w}', k, w, *rest, place(k, w)) for (k, w), rest in NAMES.items()]
TERMS_5: Dict[str, Entry] = {e.code: e for e in ENTRIES}


def origin(e: Entry) -> str:
    drawn = "Nesting and drawing are Campbell's" if e.nesting_by == 'Campbell' else 'Nesting from the placing of (5)'
    named = {'Campbell': 'title his too' if e.nesting_by == 'Campbell' else "title Campbell's",
             'draft': 'first part of the name from the draft', 'proposed': 'name proposed',
             'file': 'name from the file it came in'}[e.name_by]
    return f'{drawn}, {named}'


REMARKS = {
    '5T9-1': 'The one path, through all five and out to D, has no label, as in his drawing.',
    '5T1-1': 'Campbell letters the four arrows P1, P4, P5, P2 on his figure and P1 to P4 in his text. Here each takes the '
             'number of the centre it starts from. He says they "relate to the physical social marketplace in the expressive '
             'mode and project to the body\'s muscle spindles".',
    '5T1-2': 'Campbell says the bipolar coalescence of (5), (4) and (3) reflects the balance between R1 and R2, and '
             '"represents a coherent sympathetic urge to express felt need in behaviour". The draft nests its T2S as '
             '`((4)3)(1)(2)(5)`: the same nesting with other numbers.',
    '5T1-3': 'Campbell drew this term in correspondence and gave it no code there. That it is his T1-3 is inferred: it is the '
             'place left for (5) in Term 1. He gives T1-3 the work of restraining "potential action sequences", and what he '
             'says of this drawing does not mention restraint.',
    '5T4-2': 'The draft heads its drawing of this T0S, and one of its lists calls it T07, Goal Transfer.',
    '5T5-2': 'The draft heads its drawing of this T0O, and one of its lists calls it T05, Discretion Transfer.',
    '5T3-3': 'That the two circuits run between (3) and (2), and not to (5), is inferred. The draft draws them so.',
    '5T4-3': 'Campbell says three terms have virtual images and drew two. That this is the third is a guess from the '
             'draft, and so is the pairing of R1 and R2. Besides 5T1-3 it is the only term with both a triad and a '
             'coalesced pair. 5T1-2 has an image and no triad, so the support is weak.',
}


def describe(e: Entry, lead: int = 1, picture: bool = False) -> str:
    from .polygraph import placed       # it needs the terms of every System
    term = e.term if lead == 1 else regenerative(e.term)
    w = Words(term, lead, e.function)
    lines = [f'### {e.code} {e.name}', '']
    if picture:
        lines += [f'![{e.code}](figures/system5/{e.code}.svg)', '']
    lines += [f"`{write(term)}`: System 4's Term {e.function}, {FUNCTION[e.function]}, with Form(5) {PLACE[e.where]}. "
              f"{e.draft} in the draft. {origin(e)}.", '', placed(e.term), '', ' '.join(w.arrangement()), '']
    said = w.relations()
    lines += [f'- **{label}** {path}: {text}.' for label, path, text in said]
    lines += [''] if said else []
    end = ' '.join(w.notes() + [REMARKS[e.code]] if e.code in REMARKS else w.notes())
    return '\n'.join(lines + ([end, ''] if end else []))


def page() -> str:
    rows = ['| Code | Name | Nesting | Form(5) is | Draft code | Drawn by | Name from |', '|---|---|---|---|---|---|---|']
    source = {'Campbell': 'Campbell', 'draft': 'draft', 'file': 'file name', 'proposed': 'proposed'}
    rows += [f'| [{e.code}](#{anchor(e)}) | {e.name} | `{write(e.term)}` | {PLACE[e.where]} | {e.draft} | '
             f'{"Campbell" if e.nesting_by == "Campbell" else "this page"} | {source[e.name_by]} |' for e in ENTRIES]
    return INTRO.replace('<<TABLE>>', '\n'.join(rows)) + '\n' + '\n'.join(describe(e, picture=True) for e in ENTRIES)


def anchor(e: Entry) -> str:
    text = f'{e.code} {e.name}'.lower()
    return ''.join(c for c in text if c.isalnum() or c in ' -').replace(' ', '-')


INTRO = '''# The 20 terms of System 5

Every term of Robert Campbell's System 5, with a code, a name, a passive and an active drawing, and its relations. He drew four of them himself. The other 16 are worked out here from those four and from his System 4.

A nesting is written with each centre's number just before the bracket that closes it. `((5)4)(1)(2)(3)` is centre 5 inside centre 4, with 1, 2 and 3 apart. The centres are Host Idea(1), Conscious Knowledge(2), Emotional Knowledge(3), Routines(4) and Behavioral Form(5). The 5 in front of a code only says System 5: Campbell's T1-2 is 5T1-2 here.

"The draft" is an earlier, unpublished enumeration of these terms. It is not Campbell's.

## The codes

Campbell uses the codes T9-1, T1-1, T1-2 and T1-3 and does not explain them. This page reads them as follows. The first number is the System 4 term that is left when Form(5) is taken away. The second is where Form(5) is: **1** round everything, **2** inside Routines(4), **3** apart.

- **The drawings.** He drew and coded T9-1, T1-1 and T1-2. Form(5) is the only centre whose removal leaves Terms 9, 1 and 1.
- **The titles.** He calls System 4's Term 1 "Perception of Need" on one sheet and "Perception of the Field, Responsive Capacity" in his book. T1-1 is "The Field of Perception", and T1-2 is "Sympathetic Perception of Response Capacity". Between them they take up that title.
- **The fourth drawing** has all five centres apart and no code. On this reading it is T1-3.

Form(5) can be placed in more than 20 ways, but some give a nesting that is already there once the numbers are ignored. Term 2 with (5) apart, for example, has the nesting of 5T1-2. Nine with (5) round, three with it inside and eight with it apart give all 20, each once.

<<TABLE>>

## How the relations follow from the nesting

Energy leaves L0 through an innermost centre and crosses outward, one centre at a time.

- Where it comes out facing another centre, it completes a circuit into that centre's L0. That is a relational whole, **R**.
- When one centre holds the whole term, energy also goes out through it to D. That is a projection, **P**.

What faces what depends on how many centres share a space:

| Centres in one space | Arrangement |
|---|---|
| 1 | Energy passes through: one centre directs the next |
| 2, both innermost | They coalesce as one |
| 2 otherwise | They face each other, with R both ways |
| 3 | A triad of closed centres. Campbell: "Only triadic relationships of this general kind are mutually closed" |
| 4 | Two pairs |
| 5 | A triad and a coalesced pair |

Three things are added to that:

- **Partial coalescence.** In System 4's Term 3 the two centres that face each other each hold one more, and Campbell draws them partly coalesced. R1 and R2 then join those two, and R3 and R4 each run from one of them to the L0 the other holds. 5T3-1, 5T4-2 and 5T5-2 are drawn the same way. In 5T4-2, where (3) holds two centres, there is one more such circuit. In 5T5-2 one of the two is deeper than the other.
- **Which end.** Campbell says of Terms 2 and 4 that a circuit which could complete in (1) or (2) completes in (1), and in (2) in the regenerative mode. This page extends that. A circuit from the Idea completes in Form(5), any other completes in the Idea if it can, and otherwise in the lowest number. Where two members of a triad each hold a centre, their circuits complete in each other.
- **The figures with virtual images.** R3 of 5T1-2 and the images of 5T1-2 and 5T1-3 are copied from his drawings, not derived. The image in 5T4-3 is copied from the draft and is a guess.

The members of a triad are also linked in pairs, both ways. Those links are drawn in every triad, and listed only for 5T1-3, where he labels them.

As a check, two separate machine readings were made of his System 2 to 5 figures without being told the rule. The rule gives every labelled path they found in the System 3 and 4 figures. R1 and R2 of Term 3 have no arrowheads, so their direction could not be compared.

Each sentence is put together from the path: what the first centre is as a source, what is passed through, and what the last centre is as an end. In 5T1-2, 3 -> 4 -> 5 gives "felt need, through routines, is directed toward behaviour". Only in the forms of Term 5, Physical Action, does it say "takes form in behaviour" instead. That difference is this page's.

## What is not settled

- **The codes.** The draft reads them differently: T1-2 as Term 2 with one more centre apart, and T1-3 as Term 3 with one more apart, which is 5T3-3 here. Campbell also calls T1-1 somatic and T1-2 sympathetic, and gives T1-3 the work of the parasympathetic system. The second number may stand for those three.
- **R numbers.** Campbell's book and his one-page System 4 sheet number Terms 3 and 5 differently, and his System 3 figures differ too. Here R1 is on the side of Form, as in most of the book.
- **R3 and R4 of 5T3-1.** In System 4's Term 3 his figure and his text give these two labels to opposite loops. The figure is followed.
- **When centres partly coalesce.** He does not say, and Term 3 is his only example. Here it happens whenever both hold others, even if one is deeper. Then it is the one way two centres can face each other in which neither can go into the other: see [`CROSSINGS.md`](CROSSINGS.md#coalesced-centres).
- **Where some circuits end.** In 5T3-3, 5T5-3, 5T6-3, 5T7-3 and 5T8-3 there was more than one place a circuit could complete, and Campbell has no figure to settle it. The rule under "Which end" chose.
- **The third virtual image.** Campbell says three of the 20 terms have one, and drew two. See 5T4-3.
- **The regenerative mode.** For System 4 he describes the exchange of (1) and (2) for Terms 1, 2, 4, 5, 7 and 8, and gives Terms 3, 6 and 9 no regenerative mode. This page carries that over. It may be wrong for System 5. He describes the exchange there only for T1-1 and T1-2, but has said elsewhere that all the terms have expressive and regenerative modes.

## The drawings

Campbell drew interfaces at different sizes on different pages, and an interface below others larger than those above it. Here there is one block, 130 deep and 260 long, that is only ever turned. An opening has one size too, and so has an innermost circle in the passive view. All figures are at the same scale, so the drawings can be compared.

## Drawing them again

```bash
python3 tools/term_diagrams.py                          # every figure on this page
python3 tools/term_diagrams.py '((5)4)(1)(2)(3)'        # any System 2 to 5 term, to standard output
python3 -m torch_nnn.system5_terms --page > docs/SYSTEM5_TERMS.md
```

## The terms
'''


def main() -> None:
    if sys.argv[1:] == ['--page']:
        sys.stdout.write(page())
        return
    for code in sys.argv[1:] or list(TERMS_5):
        print(describe(TERMS_5[code]))


if __name__ == '__main__':
    main()
