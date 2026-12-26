"""
The 48 terms of System 6, by the rule that gives System 5.

    python3 -m torch_nnn.system6_terms              # every term, as Markdown
    python3 -m torch_nnn.system6_terms 6T1-2-3      # one term
    python3 -m torch_nnn.system6_terms --page       # docs/SYSTEM6_TERMS.md
    python3 -m torch_nnn.system6_terms --ts         # cognitive-core/shared-libraries/src/system6-terms.ts

Campbell drew no System 6 term. The nestings are certain: they are the 48 rooted trees
with seven nodes. The numbers on them, the codes and the words are carried on from
System 5.

A code is the System 5 term that is left when Form(6) is taken away, with one more number
for where (6) is:

    1   round everything                     all 20 closed terms
    2   inside Routines(5)                   the 8 System 5 terms in which (5) stands apart,
                                             and the two in which it is inside (4)
    3   apart                                the other 17 open terms
    4   beside Routines(5), inside (4)       one term

As in System 5, a placing that would repeat a nesting is left out. "Inside" is kept before
"apart", as Campbell has T1-2 and not a T2-3.

How far to trust the numbers: from System 4 to 5 the rule fits every term he coded. From
System 3 to 4 taking away Form(4) gives back his System 3 term in 6 cases of 9. It does not
for Terms 4, 7 and 8.
"""

import sys
from typing import Dict, List, NamedTuple, Tuple

from .algebra import kind
from .interfaces import Centre, Term, Words, analyse, matula, regenerative, write
from .system5_terms import ENTRIES as SYSTEM_5
from .system5_terms import FUNCTION, anchor

ROUTINE = {1: 'Held in Routines', 2: 'Drawing on Routines', 3: 'Facing Routines'}
FORM = {1: 'Within the Body', 2: 'Routines Filled by Form', 3: 'Answered by Form', 4: 'Routines and Form Side by Side'}
PLACE = {1: 'round everything', 2: 'inside Routines(5)', 3: 'apart', 4: 'beside Routines(5)'}


def _into(term: Term, holder: int) -> Term:
    return tuple(Centre(c.n, _into(c.inside, holder) + ((Centre(6),) if c.n == holder else ())) for c in term)


class Entry(NamedTuple):
    code: str
    function: int                 # the System 4 term
    places: Tuple[int, int]       # of 5, and of 6
    term: Term

    @property
    def name(self) -> str:
        return f'{FUNCTION[self.function]}, {ROUTINE[self.places[0]]}, {FORM[self.places[1]]}'

    @property
    def before(self) -> str:
        """The System 5 term left when (6) is taken away."""
        return f'5T{self.function}-{self.places[0]}'


def _entries() -> List[Entry]:
    out: List[Entry] = []
    seen = set()

    def take(e, where: int, term: Term) -> None:
        if matula(term) not in seen:
            seen.add(matula(term))
            out.append(Entry(f'6{e.code[1:]}-{where}', e.function, (e.where, where), term))
    for e in SYSTEM_5:
        take(e, 1, (Centre(6, e.term),))
    for e in SYSTEM_5:
        if any(c.n == 5 for c in e.term):                      # Routines stand apart
            take(e, 2, _into(e.term, 5))
    for e in SYSTEM_5:
        take(e, 3, e.term + (Centre(6),))
    for e in SYSTEM_5:
        if e.where == 2:                                       # Routines are inside (4)
            take(e, 2, _into(e.term, 5))
            take(e, 4, _into(e.term, 4))
    order = [e.code for e in SYSTEM_5]
    return sorted(out, key=lambda e: (e.places[1], order.index(e.before)))


ENTRIES: List[Entry] = _entries()
TERMS_6: Dict[str, Entry] = {e.code: e for e in ENTRIES}


def describe(e: Entry, lead: int = 1, picture: bool = False) -> str:
    term = e.term if lead == 1 else regenerative(e.term)
    w = Words(term, lead, e.function)
    lines = [f'### {e.code} {e.name}', '']
    if picture:
        lines += [f'![{e.code}](figures/system6/{e.code}.svg)', '']
    lines += [f'`{write(term)}`: {e.before} with Form(6) {PLACE[e.places[1]]}.', '', ' '.join(w.arrangement()), '']
    said = w.relations()
    lines += [f'- **{label}** {path}: {text}.' for label, path, text in said] + ([''] if said else [])
    end = ' '.join(w.notes())
    return '\n'.join(lines + ([end, ''] if end else []))


def typescript() -> str:
    """The codes and names for the running services, by Matula number."""
    rows = ''.join(f"  {matula(e.term)}: {{ code: '{e.code}', name: '{e.name}' }},\n" for e in sorted(ENTRIES, key=lambda e: matula(e.term)))
    return ('/**\n * The code and name of each System 6 term, by Matula number. See docs/SYSTEM6_TERMS.md.\n'
            ' * Written by python3 -m torch_nnn.system6_terms --ts. Do not edit.\n */\n'
            f'export const TITLES: Readonly<Record<number, {{ code: string; name: string }}>> = {{\n{rows}}};\n')


def page() -> str:
    rows = ['| Code | Name | Nesting | Kind | Matula number | R | P |', '|---|---|---|---|---|---|---|']
    for e in ENTRIES:
        labels = [r.label for r in analyse(e.term).relations if r.kind != 'identity']
        rows.append(f'| [{e.code}](#{anchor(e)}) | {e.name} | `{write(e.term)}` | {kind(matula(e.term))} | {matula(e.term)} | '
                    f'{sum(x[0] == "R" for x in labels)} | {sum(x[0] == "P" for x in labels)} |')
    return INTRO.replace('<<TABLE>>', '\n'.join(rows)) + '\n' + '\n'.join(describe(e, picture=True) for e in ENTRIES)


INTRO = '''# The 48 terms of System 6

Every System 6 term with a code, a name, a passive and an active drawing, and its relations, by the rule that gives [the 20 terms of System 5](SYSTEM5_TERMS.md). Read that page first: the notation and the rule are explained there.

**Campbell drew no System 6 term.** For System 5 the rule could be checked against his figures. Here it cannot. What is certain is the list of 48 nestings, which are all the ways of nesting six centres. The numbers on the centres, the codes, the names, the relations and the drawings are carried on from System 5.

## The centres

| | System 4 | System 5 | System 6 |
|---|---|---|---|
| Idea | 1 | 1 Host Idea | 1 Host Idea |
| Knowledge | 2 | 2 Conscious, 3 Emotional | 2 Conceptual, 3 Somatic, 4 Emotional |
| Routine | 3 | 4 Routines | 5 Routines |
| Form | 4 | 5 Behavioral Form | 6 Behavioral Form |

From System 4 to 5 Campbell divides Knowledge in two. The guess here is that System 6 divides it in three. The new centre breaks out at 2 and pushes the others down, [as at every step](SYSTEM7_TERMS.md#the-centres).

- **Conceptual (2)** is the new one. Campbell expects System 6 to show how the cerebral cortex reflects the world from each person's own perspective.
- **Somatic (3)** is what is left of Conscious once concepts stand apart: what the body senses, of itself and of what is around it. Campbell says System 5 shows how the autonomic and somatic nervous systems work together, and he ties Emotional to the autonomic one. That leaves Conscious with the somatic, which is a reading, not his words. "Conscious" would no longer tell it from Conceptual, which is conscious too.
- **Emotional (4)** is his, and it moves from 3 to 4 without changing. On his page for T9-1 emotional patterns fuel Routines, so it stays next to them.

Conceptual and Somatic are this project's names.

## The codes

A code is the System 5 term that is left when Form(6) is taken away, with one more number for where (6) is.

| Last number | Form(6) is | Terms |
|---|---|---|
| 1 | round everything | 20 |
| 2 | inside Routines(5) | 10 |
| 3 | apart | 17 |
| 4 | beside Routines(5), inside (4) | 1 |

As in System 5, a placing that repeats a nesting is left out. Putting (6) apart from 5T1-2, 5T4-2 or 5T5-2 repeats 6T1-3-2, 6T4-3-2 or 6T5-3-2. Only 6T4-2-4 needs the last place, beside (5).

The eight bridges are 6T4-2-2, 6T5-2-2, 6T3-3-2, 6T6-3-2, 6T7-3-2, 6T8-3-2, 6T9-3-2 and 6T4-2-4. All of them have Routines(5) or (4) holding Form(6).

A name has three parts: the System 4 term, where Routines(5) is, and where Form(6) is.

<<TABLE>>

The Matula number is the one the services and the atoms use, so 6T4-2-2 runs as `bridge-35`.

## What the rule adds for System 6

- **Six centres in one space** make two triads, (1)(2)(3) and (4)(5)(6).
- **A triad in which several centres hold something.** Every two of them complete circuits into each other, both ways. In 6T3-3-2 all three do, which gives six circuits.
- **A triad or a facing pair inside one member of a triad**, as in 6T6-3-3 and 6T8-3-3. Each innermost centre completes one circuit, to the end that System 5's rule picks.
- **A coalesced pair beside two that face each other.** As in 5T1-2, one relation goes round through both pairs.
- **Virtual images** are put wherever one of System 5's three arrangements with an image turns up. That gives eight terms.

As a check that the drawings show what the text says, two machine readings were made of them without being told the rule. They found 232 of the 235 labelled paths as listed here. The other three were projections drawn from too far along their path, in 6T1-2-1 and 6T8-3-1, and have been redrawn. This tests the drawings, not the rule.

## What is not settled

- **The codes.** For System 5 this reading fits all three terms Campbell coded. One System down it fits less well. Taking Form(4) from his System 4 terms leaves a System 3 term with his numbers in six cases of nine, and not for Terms 4, 7 and 8. If he had numbered System 6, some terms could carry other numbers.
- **The centre names**, above.
- **The term names** are put together from parts. They say where the centres are, not what Campbell would have seen in them.
- **Six in one space.** Four make two pairs and five make a triad and a pair, so six could also be three pairs.
- **The virtual images.** Two of the three arrangements are from Campbell's drawings. The third, a pair behind one ring of a triad, is itself a guess. It is used in 6T4-3-1 and 6T4-3-2.
- **The regenerative mode** is carried over in the same way as for System 5.

## Drawing them again

```bash
python3 tools/term_diagrams.py                          # every figure on this page and the System 5 page
python3 tools/term_diagrams.py '((1)(2)3)((5)(6)4)'     # one term, to standard output
python3 -m torch_nnn.system6_terms --page > docs/SYSTEM6_TERMS.md
```

## The terms
'''


def main() -> None:
    if sys.argv[1:] == ['--page']:
        sys.stdout.write(page())
        return
    if sys.argv[1:] == ['--ts']:
        sys.stdout.write(typescript())
        return
    for code in sys.argv[1:] or list(TERMS_6):
        print(describe(TERMS_6[code]))


if __name__ == '__main__':
    main()
