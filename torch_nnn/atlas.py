"""
One page to look up every term of Systems 4 to 9: docs/atlas/index.html.

    python3 -m torch_nnn.atlas             # docs/atlas/terms.js, the data the page reads
    python3 -m torch_nnn.atlas --site DIR  # the page with its drawings, to put on a web server

The page opens straight from a checkout and takes its drawings from docs/figures. A web server
gets them in 48 files, one for each family or part of one, instead of 1,197.

A term is found by its code, its Matula number, words, or a nesting written in any order and with
or without numbers. From a term one can go to those a flip away, to the smaller ones on its faces,
and to the larger ones it is a face of.
"""

import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, NamedTuple, Sequence

from .algebra import kind
from .apl import GROUPS
from .apl import term as apl_term
from .faces import below, define
from .flips import flips
from .interfaces import Term, Words, matula, write
from .system4_terms import ENTRIES as SYSTEM_4
from .system5_terms import ENTRIES as SYSTEM_5
from .system5_terms import PLACE as PLACE_5
from .system5_terms import REMARKS, origin
from .system6_terms import ENTRIES as SYSTEM_6
from .system6_terms import PLACE as PLACE_6
from .system7_terms import ENTRIES as SYSTEM_7
from .system7_terms import PLACE as PLACE_7
from .system7_terms import title
from .system8_terms import ENTRIES as SYSTEM_8
from .system8_terms import PLACE as PLACE_8
from .system9_terms import ENTRIES as SYSTEM_9
from .system9_terms import PLACE as PLACE_9

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
sys.path.insert(0, str(ROOT / 'tools'))

from term_diagrams import Disc, disc, settle  # noqa: E402


class Listed(NamedTuple):
    system: int
    code: str
    name: str
    function: int
    term: Term
    before: str        # the term of the System below it is made from
    how: str           # and where Form is put
    by: str            # what is Campbell's in it


def every() -> List[Listed]:
    out = [Listed(4, e.code, e.name, e.function, e.term, '', '', "Campbell's own term, drawn again here.") for e in SYSTEM_4]
    out += [Listed(5, e.code, e.name, e.function, e.term, f'T{e.function}', f'with Form(5) {PLACE_5[e.where]}', f'{origin(e)}.') for e in SYSTEM_5]
    out += [Listed(6, e.code, e.name, e.function, e.term, e.before, f'with Form(6) {PLACE_6[e.places[1]]}', '') for e in SYSTEM_6]
    for system, entries, place in ((7, SYSTEM_7, PLACE_7), (8, SYSTEM_8, PLACE_8), (9, SYSTEM_9, PLACE_9)):
        out += [Listed(system, e.code, title(e), e.function, e.term, e.before, f'with Form({system}) {place[e.where]}', '') for e in entries]
    return out


def discs(term: Term) -> List[int]:
    """The circles of the passive view, outermost first, as x, y and radius. The dark circle round them has radius 100."""
    out: List[int] = []

    def go(d: Disc, x: float, y: float) -> None:
        out.extend(round(v * scale) for v in (x, y, d.r))
        for i in d.inside:
            go(i, x + i.x, y + i.y)
    if len(term) == 1:
        whole = disc(term[0])
        scale = 100 / (whole.r + 24)
        go(whole, 0, 0)
    else:
        size, inside, _ = settle(term, False)
        scale = 100 / (size + 14)
        for i in inside:
            go(i, i.x, i.y)
    return out


def group(t: Listed) -> str:
    """The file a drawing is in on a web server: no more than 48 to a file."""
    if t.system < 7:
        return f'{t.system}'
    return f'{t.system}T{t.function}' + (f'-{kind(matula(t.term))}' if t.system == 9 else '')


def rows(terms: Sequence[Listed], site: bool = False) -> List[Dict[str, object]]:
    at = {matula(t.term): i for i, t in enumerate(terms)}
    codes = {t.code: i for i, t in enumerate(terms)}
    sequences = defaultdict(list)
    for g in GROUPS:
        sequences[matula(apl_term(g.patterns))].append([g.number, g.heading])
    out = []
    for t in terms:
        m, w = matula(t.term), Words(t.term, 1, t.function)
        row: Dict[str, object] = {
            'c': t.code, 'n': t.name, 's': t.system, 'k': t.function, 't': write(t.term), 'm': m, 'o': kind(m), 'd': discs(t.term),
            'a': ' '.join(w.arrangement()), 'r': w.relations(), 'x': ' '.join(w.notes() + ([REMARKS[t.code]] if t.code in REMARKS else [])),
            'f': define(t.term), 'u': [at[x] for x in dict.fromkeys(flips(m).values()) if x != m],
            'b': [[at[x], times] for x, times in below(m)] if t.system > 4 else []}
        if t.before:
            row['p'] = [codes[t.before], t.how]
        if t.by:
            row['y'] = t.by
        if m in sequences:
            row['q'] = sequences[m]
        if site:
            row['g'] = group(t)
        out.append(row)
    return out


def data(site: bool = False) -> str:
    lines = [json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in rows(every(), site)]
    return ('// Every term of Systems 4 to 9, one to a line. Written by python3 -m torch_nnn.atlas. What the letters stand for is in atlas.py.\n'
            'window.TERMS = [\n' + ',\n'.join(lines) + '\n];\n')


def build(folder: Path) -> None:
    """The page as a website of its own."""
    (folder / 'drawings').mkdir(parents=True, exist_ok=True)
    shutil.copy(DOCS / 'atlas' / 'index.html', folder / 'index.html')
    (folder / 'terms.js').write_text(data(True), encoding='utf-8')
    found: Dict[str, Dict[str, str]] = defaultdict(dict)
    for t in every():
        found[group(t)][t.code] = (DOCS / 'figures' / f'system{t.system}' / f'{t.code}.svg').read_text(encoding='utf-8')
    for name, drawings in found.items():
        (folder / 'drawings' / f'{name}.json').write_text(json.dumps(drawings, ensure_ascii=False, indent=0), encoding='utf-8')
    print(f'{len(found)} files of drawings')


def main() -> None:
    if '--site' in sys.argv:
        build(Path(sys.argv[sys.argv.index('--site') + 1]))
        return
    (DOCS / 'atlas' / 'terms.js').write_text(data(), encoding='utf-8')
    print('atlas/terms.js')


if __name__ == '__main__':
    main()
