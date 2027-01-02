"""
One page to look up every term of Systems 4 to 10: docs/atlas/index.html.

    python3 -m torch_nnn.atlas             # docs/atlas/terms.js and docs/atlas/text/, the data the page reads
    python3 -m torch_nnn.atlas --site DIR  # the page with its drawings, to put on a web server

terms.js has what the list and the search need of every term. What faces what, the relations and
the rest are in one file for each System, which the page reads when a term of that System is shown
or a search needs the descriptions.

The page opens straight from a checkout and takes its drawings from docs/figures. A web server
gets them in 121 files of up to 30, instead of 3,039.

A term is found by its code, its Matula number, its partition, its orbit, its image from the myths (see
archetypes), the pattern of Alexander's it belongs to (see apl_world), words, or a nesting written in any order and with or without numbers. From a term one can go to those a flip away, to the smaller ones on its faces,
and to the larger ones it is a face of.
"""

import json
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, NamedTuple, Sequence

from .algebra import kind
from .apl import GROUPS, nest
from .apl import term as apl_term
from .apl import title as pattern
from .apl_world import PATTERNS, choice, nine, seats
from .archetypes import name as image
from .faces import below, define
from .flips import flips
from .interfaces import Term, Words, matula, write
from .polygraph import lowest, made_of, partition, place, plus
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
from .system10_terms import ENTRIES as SYSTEM_10
from .system10_terms import PLACE as PLACE_10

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
    for system, entries, where in ((7, SYSTEM_7, PLACE_7), (8, SYSTEM_8, PLACE_8), (9, SYSTEM_9, PLACE_9), (10, SYSTEM_10, PLACE_10)):
        out += [Listed(system, e.code, title(e), e.function, e.term, e.before, f'with Form({system}) {where[e.where]}', '') for e in entries]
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


def files(terms: Sequence[Listed]) -> Dict[str, str]:
    """The file each drawing is in on a web server, by code: a System or a family, cut into pieces of 30."""
    seen: Counter = Counter()
    out = {}
    for t in terms:
        name = f'{t.system}' if t.system < 7 else f'{t.system}T{t.function}'
        out[t.code] = f'{name}-{seen[name] // 30 + 1}'
        seen[name] += 1
    return out


def rows(terms: Sequence[Listed], site: bool = False) -> List[Dict[str, object]]:
    at = {matula(t.term): i for i, t in enumerate(terms)}
    codes = {t.code: i for i, t in enumerate(terms)}
    sequences = defaultdict(list)
    for g in GROUPS:
        sequences[matula(apl_term(g.patterns))].append([g.number, g.heading])
    patterns = {m: p for p, m in seats().items()}
    where = files(terms) if site else {}
    out = []
    for t in terms:
        m = matula(t.term)
        row: Dict[str, object] = {
            'c': t.code, 'n': t.name, 's': t.system, 'k': t.function, 't': write(t.term), 'm': m, 'o': kind(m), 'd': discs(t.term),
            'i': plus(partition(m)), 'l': lowest(m), 'e': image(m),
            'u': [at[x] for x in dict.fromkeys(flips(m).values()) if x != m],
            'b': [[at[x], times] for x, times in below(m)] if t.system > 4 else []}
        if t.before:
            row['p'] = [codes[t.before], t.how]
        if t.by:
            row['y'] = t.by
        if m in sequences:
            row['q'] = sequences[m]
        if m in patterns:
            row['v'] = [patterns[m], write(nest(choice(nine(patterns[m]), m)))]
        if site:
            row['g'] = where[t.code]
        out.append(row)
    return out


def said(t: Listed) -> List[object]:
    """What faces what, the relations, the notes on them, what each centre holds, and what fills its circles with its place in its orbit."""
    w = Words(t.term, 1, t.function)
    return [' '.join(w.arrangement()), w.relations(), ' '.join(w.notes() + ([REMARKS[t.code]] if t.code in REMARKS else [])), define(t.term),
            f'{made_of(t.term)} {place(matula(t.term))}']


def _lines(items: Sequence[object]) -> str:
    return ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in items)


def data(site: bool = False) -> Dict[str, str]:
    """The files the page reads, by their path beside it."""
    terms = every()
    out = {'terms.js': '// Every term of Systems 4 to 10, one to a line. Written by python3 -m torch_nnn.atlas. What the letters stand for is in atlas.py.\n'
                       f'window.PATTERNS = {json.dumps([pattern(p) for p in PATTERNS], ensure_ascii=False)}\n'
                       f'window.TERMS = [\n{_lines(rows(terms, site))}\n];\n'}
    for system in sorted({t.system for t in terms}):
        out[f'text/{system}.js'] = f'window.TEXT({system}, [\n{_lines([said(t) for t in terms if t.system == system])}\n]);\n'
    return out


def write_data(folder: Path, site: bool = False) -> None:
    for name, text in data(site).items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding='utf-8')


def build(folder: Path) -> None:
    """The page as a website of its own."""
    (folder / 'drawings').mkdir(parents=True, exist_ok=True)
    shutil.copy(DOCS / 'atlas' / 'index.html', folder / 'index.html')
    write_data(folder, True)
    found: Dict[str, Dict[str, str]] = defaultdict(dict)
    terms = every()
    where = files(terms)
    for t in terms:
        found[where[t.code]][t.code] = (DOCS / 'figures' / f'system{t.system}' / f'{t.code}.svg').read_text(encoding='utf-8')
    for name, drawings in found.items():
        (folder / 'drawings' / f'{name}.json').write_text(json.dumps(drawings, ensure_ascii=False, indent=0), encoding='utf-8')
    print(f'{len(found)} files of drawings')


def main() -> None:
    if '--site' in sys.argv:
        build(Path(sys.argv[sys.argv.index('--site') + 1]))
        return
    write_data(DOCS / 'atlas')
    print('atlas/terms.js and atlas/text')


if __name__ == '__main__':
    main()
