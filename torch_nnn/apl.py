"""
The 36 sequences of A Pattern Language as Campbell terms.

    python3 -m torch_nnn.apl           # one line for each sequence
    python3 -m torch_nnn.apl --page    # docs/APL_TERMS.md
    python3 -m torch_nnn.apl --atoms > atomspace/apl_terms.scm

Christopher Alexander's 253 patterns run from larger to smaller, in 36 groups. Each pattern
names larger ones that it helps to complete and smaller ones that complete it. Put every
pattern inside the one it helps to complete and a group becomes a nesting of centres, which
is what a term is: n patterns give a term of System n.

A pattern often helps to complete several others, so there is a choice of where to put it.
This module takes the nearest larger pattern and reports what the other choices would give.
What no choice can change is how many patterns in a group have nothing larger there, its tops.
One top makes the term closed. With more than one it is open or a bridge.

The links are in apl_links.json, read from the pages by tools/apl_links.py.
"""

import json
import random
import sys
from collections import Counter, defaultdict
from itertools import product
from math import prod
from pathlib import Path
from typing import Callable, Dict, Iterator, List, NamedTuple, Sequence, Set, Tuple

from .algebra import kind
from .interfaces import Centre, Term, matula, parse, write
from .system5_terms import ENTRIES as SYSTEM_5_ENTRIES
from .system5_terms import FUNCTION, SYSTEM_4
from .system6_terms import ENTRIES as SYSTEM_6_ENTRIES
from .system7_terms import ENTRIES as SYSTEM_7_ENTRIES
from .system7_terms import title as name_of
from .system8_terms import ENTRIES as SYSTEM_8_ENTRIES
from .system9_terms import ENTRIES as SYSTEM_9_ENTRIES
from .system10_terms import ENTRIES as SYSTEM_10_ENTRIES

_DATA = json.loads(Path(__file__).with_name('apl_links.json').read_text(encoding='utf-8'))
_PATTERNS = {p['number']: p for p in _DATA['patterns']}

TITLES: Dict[int, str] = {n: p['title'] for n, p in _PATTERNS.items()}
CATEGORIES = {'Towns': range(1, 95), 'Buildings': range(95, 205), 'Construction': range(205, 254)}


class Group(NamedTuple):
    """One of the 36 sequences."""
    number: int
    heading: str
    category: str
    patterns: Tuple[int, ...]


GROUPS: List[Group] = [
    Group(i, s['heading'], next(c for c, r in CATEGORIES.items() if s['patterns'][0] in r), tuple(s['patterns']))
    for i, s in enumerate(_DATA['sequences'], 1)]


def _larger() -> Dict[int, Tuple[int, ...]]:
    """
    The patterns each one helps to complete. A link counts if either end states it. The language
    runs from larger to smaller, so only earlier patterns can be larger: links that say otherwise
    are cross-references and are left out.
    """
    found = {n: {m for m in p['larger'] if m < n} for n, p in _PATTERNS.items()}
    for n, p in _PATTERNS.items():
        for m in p['smaller']:
            if m > n:
                found[m].add(n)
    return {n: tuple(sorted(f)) for n, f in found.items()}


LARGER: Dict[int, Tuple[int, ...]] = _larger()

Choice = Dict[int, int]     # each pattern to the one that holds it, 0 for none


def holders(patterns: Sequence[int]) -> Dict[int, Tuple[int, ...]]:
    """For each pattern of a group, the members of the group that could hold it."""
    group = set(patterns)
    return {p: tuple(q for q in LARGER[p] if q in group) for p in patterns}


def tops(patterns: Sequence[int]) -> List[int]:
    """The patterns with nothing larger in the group."""
    return [p for p, held_by in holders(patterns).items() if not held_by]


def nest(choice: Choice) -> Term:
    """The term made by putting each pattern inside its holder. A pattern keeps its number as its centre's."""
    inside: Dict[int, List[int]] = defaultdict(list)
    for p, holder in choice.items():
        inside[holder].append(p)

    def fill(holder: int) -> Term:
        return tuple(Centre(p, fill(p)) for p in inside[holder])
    return fill(0)


def term(patterns: Sequence[int], pick: Callable[[Tuple[int, ...]], int] = max) -> Term:
    """The group as a term, each pattern inside its nearest larger one. Any other pick can be given."""
    return nest({p: pick(held_by) if held_by else 0 for p, held_by in holders(patterns).items()})


def choices(patterns: Sequence[int]) -> Iterator[Choice]:
    """Every way to put each pattern inside one of the patterns it helps to complete."""
    held = holders(patterns)
    for picked in product(*(h or (0,) for h in held.values())):
        yield dict(zip(held, picked))


def shapes(patterns: Sequence[int]) -> Set[int]:
    """The different terms, as Matula numbers, that the choices lead to."""
    return {matula(nest(c)) for c in choices(patterns)}


CODES: Dict[int, Tuple[str, str]] = {
    **{matula(parse(text)): (f'T{k}', FUNCTION[k]) for k, text in SYSTEM_4.items()},
    **{matula(e.term): (e.code, e.name) for e in (*SYSTEM_5_ENTRIES, *SYSTEM_6_ENTRIES)},
    **{matula(e.term): (e.code, name_of(e)) for e in (*SYSTEM_7_ENTRIES, *SYSTEM_8_ENTRIES, *SYSTEM_9_ENTRIES, *SYSTEM_10_ENTRIES)}}


# --- is it more than chance? ------------------------------------------------------------------

class Score(NamedTuple):
    links: int      # links whose two ends are in the same group
    closed: int     # groups of two or more with a single top


def score(groups: Sequence[Sequence[int]]) -> Score:
    links = closed = 0
    for patterns in groups:
        first, count = patterns[0], 0
        for p in patterns:
            inside = sum(q >= first for q in LARGER[p])     # groups are runs, so this is enough
            links += inside
            count += not inside
        closed += count == 1 and len(patterns) > 1
    return Score(links, closed)


def chance(trials: int, seed: int = 0) -> List[Score]:
    """Scores for the same 253 patterns cut into runs of the same 36 lengths, in random order."""
    rnd = random.Random(seed)
    lengths = [len(g.patterns) for g in GROUPS]
    found = []
    for _ in range(trials):
        rnd.shuffle(lengths)
        starts = [1]
        for length in lengths:
            starts.append(starts[-1] + length)
        found.append(score([range(a, b) for a, b in zip(starts, starts[1:])]))
    return found


# --- atoms ------------------------------------------------------------------------------------

def sequence_name(g: Group) -> str:
    """Its name in the AtomSpace files of cogpy/cog253, so that the two can be loaded together."""
    return f'Sequence-{g.number}-{g.heading}'


def atoms() -> List[str]:
    """
    The sequences joined to their terms. What the links settle:

        helps-complete   a pattern, a larger one in its sequence
        top-of           a pattern with nothing larger in the sequence, the sequence
        allows-kind      a sequence, a kind that some choice of holders gives
        has-kind         a sequence, its kind, when every choice gives the same

    and what is only the nearest reading:

        nearest-holder   a pattern, the one it is put inside
        nearest-term     a sequence, the term that makes
    """
    from .atomese import evaluation, link
    from .flips import flips
    out, used = [], {}
    for g in GROUPS:
        me, held = sequence_name(g), holders(g.patterns)
        m = matula(term(g.patterns))
        used[m] = len(g.patterns)
        out += [evaluation('helps-complete', f'Pattern-{p}', f'Pattern-{q}') for p, h in held.items() for q in h]
        out += [evaluation('top-of', f'Pattern-{p}', me) for p in tops(g.patterns)]
        kinds = sorted({kind(x) for x in shapes(g.patterns)})
        out += [evaluation('allows-kind', me, k) for k in kinds]
        if len(kinds) == 1:
            out.append(evaluation('has-kind', me, kinds[0]))
        out += [evaluation('nearest-holder', f'Pattern-{p}', f'Pattern-{max(h)}') for p, h in held.items() if h]
        out.append(evaluation('nearest-term', me, f'matula:{m}'))
    for m, n in sorted(used.items()):
        out += [link('InheritanceLink', f'matula:{m}', f'A000081-order-{n + 1}'), evaluation('has-kind', f'matula:{m}', kind(m))]
        if m in CODES:
            out += [evaluation('has-term-code', f'matula:{m}', CODES[m][0]), evaluation('has-term-name', f'matula:{m}', CODES[m][1])]
        out += [evaluation('flips-to', f'matula:{m}', f'matula:{x}', p) for p, x in flips(m).items() if x != m and x in used]
    return out


# --- output -----------------------------------------------------------------------------------

def title(n: int) -> str:
    return TITLES[n].capitalize()


def main() -> None:
    if '--atoms' in sys.argv:
        found = atoms()
        print(";;; The 36 sequences of A Pattern Language joined to Campbell's terms. See docs/APL_TERMS.md.\n"
              f';;; Written by python3 -m torch_nnn.apl --atoms. {len(found)} atoms.\n'
              '(use-modules (opencog))\n\n' + '\n'.join(found))
        return
    if '--page' in sys.argv:
        from .apl_page import page
        path = Path(__file__).resolve().parent.parent / 'docs' / 'APL_TERMS.md'
        path.write_text(page(), encoding='utf-8')
        print(path.name)
        return
    for g in GROUPS:
        t = term(g.patterns)
        code, name = CODES.get(matula(t), ('', ''))
        ways = prod(len(h) or 1 for h in holders(g.patterns).values())
        print(f'{g.number:2} {kind(matula(t)):7}{write(t):58} {len(shapes(g.patterns)):3} of {ways:<4}'
              f'{code:8}{g.heading}')
    print(dict(Counter(kind(matula(term(g.patterns))) for g in GROUPS)), score([g.patterns for g in GROUPS]))


if __name__ == '__main__':
    main()
