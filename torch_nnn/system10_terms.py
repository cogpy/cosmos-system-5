"""
The 1,842 terms of System 10, by the rule of Systems 8 and 9 with one place added.

    python3 -m torch_nnn.system10_terms                    # every term, one to a line
    python3 -m torch_nnn.system10_terms 10T3-1-3-2-4-2-7   # one term, with its faces and flips
    python3 -m torch_nnn.system10_terms --page             # docs/SYSTEM10_TERMS.md and docs/system10/

A code is the System 9 term that is left when Form(10) is taken away, with one more number for
where (10) is. The first six places are those of system8_terms, and they reach 1,841 terms. The
one they miss is two equal branches, each one centre round two equal pairs. It needs a seventh: in the branch
that Routines is in, but inside another innermost centre there.
"""

import sys
from pathlib import Path
from typing import Dict, List

from .algebra import kind
from .interfaces import Term, matula, write
from .matula import prime_index
from .system7_terms import Entry, carry_on, entries
from .system9_terms import ENTRIES as SYSTEM_9

PLACE = {1: 'round everything', 2: 'inside Routines(9)', 3: 'apart', 4: 'beside Routines(9), inside what holds it',
         5: 'in another branch, inside an innermost centre', 6: 'in another branch, beside an innermost centre',
         7: 'in the branch of Routines(9), inside another innermost centre'}

ENTRIES: List[Entry] = entries(10, carry_on([(e.code, e.term) for e in SYSTEM_9], elsewhere=True))
TERMS_10: Dict[str, Entry] = {e.code: e for e in ENTRIES}


def part(term: Term) -> str:
    """
    Closed, open or bridge, and for the first two what is left without the outer or the lone centre:
    'closed-open' is a closed term round an open one. It keeps the pages to 68 terms each.
    """
    m = matula(term)
    which = kind(m)
    return which if which == 'bridge' else f'{which}-{kind(prime_index(m) if which == "closed" else m // 2)}'


def main() -> None:
    if '--page' in sys.argv:
        from .system7_page import write_pages
        from .system10_page import pages
        write_pages(Path(__file__).resolve().parent.parent / 'docs', pages())
        return
    if not sys.argv[1:]:
        for e in ENTRIES:
            print(f'{e.code:18} {write(e.term):34} {matula(e.term):7}  {e.name}')
        return
    from .faces import show
    unknown = [code for code in sys.argv[1:] if code not in TERMS_10]
    if unknown:
        sys.exit(f"no System 10 term has the code {', '.join(unknown)}")
    for code in sys.argv[1:]:
        show(code)


if __name__ == '__main__':
    main()
