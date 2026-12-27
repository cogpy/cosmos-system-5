"""
The 115 terms of System 7, by the rule that gives System 6.

    python3 -m torch_nnn.system7_terms              # every term, one to a line
    python3 -m torch_nnn.system7_terms 7T4-2-2-1    # one term, with its faces and flips
    python3 -m torch_nnn.system7_terms --page       # docs/SYSTEM7_TERMS.md and docs/system7/

A code is the System 6 term that is left when Form(7) is taken away, with one more number for
where (7) is:

    1   round everything                       48 terms, all the closed ones
    2   inside Routines(6)                     22
    3   apart                                  40
    4   beside Routines(6), inside (5)          5

A placing that repeats a nesting is left out, and they are tried in the same order as for System 6.
So nothing here is chosen anew. The rule happens to reach every term of System 7. It does not
reach every term of System 8.

What is certain is the list: all ways of nesting seven centres. The numbers on them, and so the
codes, are carried on. The new centre in meaning is 2, Virtual Knowledge, which pushes the others
down. The codes count by Form instead, as Campbell's do. docs/SYSTEM7_TERMS.md has both.
"""

import sys
from pathlib import Path
from typing import Dict, List, NamedTuple, Sequence, Tuple

from .interfaces import NAMES, Centre, Term, centres, matula, write
from .system5_terms import FUNCTION
from .system6_terms import ENTRIES as SYSTEM_6
from .system6_terms import FORM

PLACE = {1: 'round everything', 2: 'inside Routines(6)', 3: 'apart', 4: 'beside Routines(6), inside (5)'}
# What the centres are called inside the name of a term, and with the article where one is needed.
SHORT = {'Host Idea': 'Idea', 'Archetypal Knowledge': 'Archetype', 'Creative Knowledge': 'Making', 'Civic Knowledge': 'World', 'Role Knowledge': 'Role',
         'Virtual Knowledge': 'Will', 'Conceptual Knowledge': 'Thought', 'Somatic Knowledge': 'Senses', 'Emotional Knowledge': 'Emotion',
         'Routines': 'Routines', 'Behavioral Form': 'Form'}
ARTICLE = {'Senses': 'the Senses', 'Role': 'a Role'}


class Entry(NamedTuple):
    code: str
    function: int       # the System 4 term it comes from
    before: str         # the term of the System below that is left when Form is taken away
    where: int          # the place of Form
    term: Term

    @property
    def name(self) -> str:
        """The name of the System 4 term. It belongs to the family, not to this term alone."""
        return FUNCTION[self.function]


def put(term: Term, new: int, holder: int) -> Term:
    """The term with a new innermost centre inside holder, 0 being the outside."""
    def go(t: Term) -> Term:
        return tuple(Centre(c.n, go(c.inside) + ((Centre(new),) if c.n == holder else ())) for c in t)
    return go(term) + ((Centre(new),) if holder == 0 else ())


def carry_on(previous: Sequence[Tuple[str, Term]], elsewhere: bool = False) -> List[Tuple[str, int, Term]]:
    """
    The next System from the terms of the last, each with its code: (code before, place, term).

    The last centre is Form and the one before it Routines. This is the rule of system6_terms, for
    any System. With elsewhere, Form can also go into a branch that Routines is not in: 5 inside an
    innermost centre there, 6 beside it. Or it can go inside another innermost centre of the branch
    that Routines is in, which is 7. Those come last, so they only fill what is still missing.
    """
    out: List[Tuple[str, int, Term]] = []
    seen = set()

    def take(code: str, where: int, term: Term) -> None:
        if matula(term) not in seen:
            seen.add(matula(term))
            out.append((code, where, term))

    routines = sum(1 for _ in centres(previous[0][1]))
    form = routines + 1
    holder = {code: next((c.n for c in centres(t) if any(x.n == routines for x in c.inside)), 0) for code, t in previous}
    for code, t in previous:
        take(code, 1, (Centre(form, t),))
    for code, t in previous:
        if not holder[code]:
            take(code, 2, put(t, form, routines))
    for code, t in previous:
        take(code, 3, put(t, form, 0))
    for code, t in previous:
        if holder[code]:
            take(code, 2, put(t, form, routines))
            take(code, 4, put(t, form, holder[code]))
    for code, t in previous if elsewhere else ():
        for branch in t:
            there = list(centres((branch,)))
            if all(c.n != routines for c in there):
                over = {x.n: c.n for c in there for x in c.inside}
                for n in sorted(c.n for c in there if not c.inside):
                    take(code, 5, put(t, form, n))
                    if n in over:
                        take(code, 6, put(t, form, over[n]))
    for code, t in previous if elsewhere else ():
        for branch in t:
            there = list(centres((branch,)))
            if any(c.n == routines for c in there):
                for n in sorted(c.n for c in there if not c.inside and c.n != routines):
                    take(code, 7, put(t, form, n))
    order = [code for code, _ in previous]
    return sorted(out, key=lambda e: (e[1], order.index(e[0])))


def entries(system: int, found: Sequence[Tuple[str, int, Term]]) -> List[Entry]:
    return [Entry(f"{system}T{before.split('T')[1]}-{where}", int(before.split('T')[1].split('-')[0]), before, where, term) for before, where, term in found]


ENTRIES: List[Entry] = entries(7, carry_on([(e.code, e.term) for e in SYSTEM_6]))
TERMS_7: Dict[str, Entry] = {e.code: e for e in ENTRIES}


def title(e: Entry) -> str:
    """
    A name in the way of System 6, for any System from here on: the System 4 term, then where each
    centre from (5) on is, seen from the one before it. Routines and Form are always the last two.
    """
    system = int(e.code.split('T')[0])
    short = {n: SHORT[name] for n, name in NAMES[system].items()}
    out = [e.name]
    for n, place in zip(range(5, system + 1), map(int, e.code.split('-')[1:])):
        the = ARTICLE.get(short[n], short[n])
        holder = next((c for c in centres(e.term) if any(x.n == n for x in c.inside)), None)
        if place == 4:
            out.append(f'{short[n - 1]} and {short[n]} Side by Side')
        elif place in (5, 7):
            out.append(f"{short[holder.n]} {'Filled by Form' if n == system else f'Drawing on {the}'}")
        elif place == 6:
            out.append(f'{short[min(x.n for x in holder.inside if x.n != n)]} and {short[n]} Side by Side')
        else:
            out.append(FORM[place] if n == system else f"{('Held in', 'Drawing on', 'Facing')[place - 1]} {the}")
    return ', '.join(out)


def main() -> None:
    if '--page' in sys.argv:
        from .system7_page import pages, write_pages
        write_pages(Path(__file__).resolve().parent.parent / 'docs', pages())
        return
    if not sys.argv[1:]:
        for e in ENTRIES:
            print(f'{e.code:11} {write(e.term):24} {matula(e.term):5}  {e.name}')
        return
    from .faces import show
    unknown = [code for code in sys.argv[1:] if code not in TERMS_7]
    if unknown:
        sys.exit(f"no System 7 term has the code {', '.join(unknown)}")
    for code in sys.argv[1:]:
        show(code)


if __name__ == '__main__':
    main()
