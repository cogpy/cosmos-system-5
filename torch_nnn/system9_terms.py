"""
The 719 terms of System 9, by the rule of System 8.

    python3 -m torch_nnn.system9_terms                  # every term, one to a line
    python3 -m torch_nnn.system9_terms 9T3-1-3-3-2-5    # one term, with its faces and flips
    python3 -m torch_nnn.system9_terms --page           # docs/SYSTEM9_TERMS.md and docs/system9/

A code is the System 8 term that is left when Form(9) is taken away, with one more number for
where (9) is. The six places are those of system8_terms, and nothing is added.
"""

import sys
from pathlib import Path
from typing import Dict, List

from .interfaces import matula, write
from .system7_terms import Entry, carry_on, entries
from .system8_terms import ENTRIES as SYSTEM_8

PLACE = {1: 'round everything', 2: 'inside Routines(8)', 3: 'apart', 4: 'beside Routines(8), inside what holds it',
         5: 'in another branch, inside an innermost centre', 6: 'in another branch, beside an innermost centre'}

ENTRIES: List[Entry] = entries(9, carry_on([(e.code, e.term) for e in SYSTEM_8], elsewhere=True))
TERMS_9: Dict[str, Entry] = {e.code: e for e in ENTRIES}


def main() -> None:
    if '--page' in sys.argv:
        from .system9_page import pages
        docs = Path(__file__).resolve().parent.parent / 'docs'
        for name, text in pages().items():
            (docs / name).parent.mkdir(exist_ok=True)
            (docs / name).write_text(text, encoding='utf-8')
            print(name)
        return
    if not sys.argv[1:]:
        for e in ENTRIES:
            print(f'{e.code:15} {write(e.term):30} {matula(e.term):6}  {e.name}')
        return
    from .faces import show
    unknown = [code for code in sys.argv[1:] if code not in TERMS_9]
    if unknown:
        sys.exit(f"no System 9 term has the code {', '.join(unknown)}")
    for code in sys.argv[1:]:
        show(code)


if __name__ == '__main__':
    main()
