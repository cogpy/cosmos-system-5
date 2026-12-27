"""
The 286 terms of System 8, by the rule of System 7 with one thing added.

    python3 -m torch_nnn.system8_terms                # every term, one to a line
    python3 -m torch_nnn.system8_terms 8T3-3-3-2-5    # one term, with its faces and flips
    python3 -m torch_nnn.system8_terms --page         # docs/SYSTEM8_TERMS.md and docs/system8/

A code is the System 7 term that is left when Form(8) is taken away, with one more number for
where (8) is:

    1   round everything                                     115 terms, all the closed ones
    2   inside Routines(7)                                    55
    3   apart                                                 98
    4   beside Routines(7), inside what holds it              14
    5   in another branch, inside an innermost centre          2
    6   in another branch, beside an innermost centre          2

The first four are those of Systems 6 and 7. They reach 282 terms. In the other four Form is in
a branch that Routines is not in, so the last two placings repeat 2 and 4 over there. Systems 6
and 7 need neither, and with them the rule also reaches all 719 terms of System 9, in system9_terms.
"""

import sys
from pathlib import Path
from typing import Dict, List

from .interfaces import centres, matula, write
from .system6_terms import FORM, ROUTINE
from .system7_terms import ENTRIES as SYSTEM_7
from .system7_terms import EMOTION, SIDE_BY_SIDE, Entry, carry_on, entries

PLACE = {1: 'round everything', 2: 'inside Routines(7)', 3: 'apart', 4: 'beside Routines(7), inside what holds it',
         5: 'in another branch, inside an innermost centre', 6: 'in another branch, beside an innermost centre'}

ENTRIES: List[Entry] = entries(8, carry_on([(e.code, e.term) for e in SYSTEM_7], elsewhere=True))
TERMS_8: Dict[str, Entry] = {e.code: e for e in ENTRIES}

SENSES = {1: 'Held in the Senses', 2: 'Drawing on the Senses', 3: 'Facing the Senses'}
SHORT = {1: 'Idea', 5: 'Senses'}         # what Form is with when it is away from Routines


def title(e: Entry) -> str:
    """A name in the way of Systems 6 and 7: the System 4 term, then where (5), (6), (7) and (8) are."""
    a, b, c, d = map(int, e.code.split('-')[1:])
    if d in FORM:
        form = FORM[d]
    else:
        holder = next(x for x in centres(e.term) if any(i.n == 8 for i in x.inside))
        form = f'{SHORT[holder.n]} Filled by Form' if d == 5 else f'{SHORT[next(i.n for i in holder.inside if i.n != 8)]} and Form Side by Side'
    return f"{e.name}, {SENSES[a]}, {({**EMOTION, 4: 'Senses and Emotion Side by Side'})[b]}, {({**ROUTINE, 4: SIDE_BY_SIDE})[c]}, {form}"


def main() -> None:
    if '--page' in sys.argv:
        from .system7_page import write_pages
        from .system8_page import pages
        write_pages(Path(__file__).resolve().parent.parent / 'docs', pages())
        return
    if not sys.argv[1:]:
        for e in ENTRIES:
            print(f'{e.code:13} {write(e.term):27} {matula(e.term):6}  {e.name}')
        return
    from .faces import show
    unknown = [code for code in sys.argv[1:] if code not in TERMS_8]
    if unknown:
        sys.exit(f"no System 8 term has the code {', '.join(unknown)}")
    for code in sys.argv[1:]:
        show(code)


if __name__ == '__main__':
    main()
