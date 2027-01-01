"""
The terms on the simplex: which face each centre holds.

    python3 -m torch_nnn.faces            # the nine terms of System 4
    python3 -m torch_nnn.faces 6T4-2-2    # one term of Systems 4 to 10
    python3 -m torch_nnn.faces --page     # docs/FACES.md

System n has n centres, the corners of a simplex. Any set of corners is a face of it, from the
void with none to the whole with all n. A centre holds itself and everything inside it, so it
holds a face, and a term is a choice of one face for each centre.

Two facts make this a definition of the terms and not only a picture.

    An edge joins two centres, and there a term says one of three things: the first is inside the
    second, the second is inside the first, or they are apart. A triangle joins three. Marks on
    the edges make a term exactly when every triangle by itself is a term of System 3. No larger
    face adds a rule.

    Rub out one centre and what is left is a term of the System below, on the opposite face. In
    Systems 3 to 8 those n smaller terms tell every term from every other.

With the corners as six yes-or-no marks, a face is one of 64 patterns, and a centre joining a
face is one of 192 changes of a single mark. A flip swaps one centre's change for the opposite one.
"""

import sys
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from typing import Dict, FrozenSet, Iterator, List, Sequence, Set, Tuple

from .interfaces import NAMES, Centre, Term, centres, matula, parse
from .matula import nth_prime, prime_factorization, prime_index
from .system5_terms import FUNCTION, SYSTEM_4
from .system5_terms import ENTRIES as SYSTEM_5_ENTRIES
from .system6_terms import ENTRIES as SYSTEM_6_ENTRIES
from .system7_terms import ENTRIES as SYSTEM_7_ENTRIES
from .system7_terms import title
from .system8_terms import ENTRIES as SYSTEM_8_ENTRIES
from .system9_terms import ENTRIES as SYSTEM_9_ENTRIES
from .system10_terms import ENTRIES as SYSTEM_10_ENTRIES

Face = FrozenSet[int]

LETTERS = 'vefchtmxzy'    # by number of corners: vertex, edge, face, cell, hypercell and five more
WORDS = ('vertex', 'edge', 'face', 'cell', 'hypercell', 'hexatheron', 'heptametron', 'octaexon', 'enneazetton')

# Campbell's four terms of System 3, with 1 the idea, 2 the routine and 3 the form
SYSTEM_3 = {1: '(((1)2)3)', 2: '((1)2)(3)', 3: '((2)(3)1)', 4: '(1)(2)(3)'}
ROLE_3 = {1: 'discretion', 2: 'means', 3: 'goal', 4: 'consequence'}


# --- a term as faces --------------------------------------------------------------------------

def nested(inside: Dict[int, List[int]], holder: int = 0) -> Term:
    """The term where each centre holds those listed for it, 0 being the outside."""
    return tuple(Centre(n, nested(inside, n)) for n in inside[holder])


def held(term: Term) -> Dict[int, Face]:
    """The face each centre holds: itself and all that is inside it."""
    return {c.n: frozenset(x.n for x in centres((c,))) for c in centres(term)}


def from_faces(faces: Dict[int, Face]) -> Term:
    """The term again. Each centre goes inside the smallest face it shares, other than its own."""
    inside: Dict[int, List[int]] = {n: [] for n in (0, *faces)}
    for n in sorted(faces):
        around = [m for m in faces if m != n and n in faces[m]]
        inside[min(around, key=lambda m: len(faces[m])) if around else 0].append(n)
    return nested(inside)


def signature(term: Term) -> Tuple[int, ...]:
    """How many centres hold a vertex, an edge, a face, a cell and so on."""
    sizes = Counter(len(f) for f in held(term).values())
    return tuple(sizes[k] for k in range(1, sum(sizes.values()) + 1))


# --- edges and triangles ----------------------------------------------------------------------

Marks = Dict[Tuple[int, int], str]


def marks(term: Term) -> Marks:
    """What a term says on each edge (a, b): '<' a is inside b, '>' b is inside a, '|' they are apart."""
    faces = held(term)
    return {(a, b): '<' if a in faces[b] else '>' if b in faces[a] else '|' for a, b in combinations(sorted(faces), 2)}


def numbered(n: int) -> Iterator[Term]:
    """Every term on the centres 1 to n, counting different numberings as different: (n + 1)^(n - 1) of them."""
    names = range(1, n + 1)
    for holders in product(range(n + 1), repeat=n):
        inside: Dict[int, List[int]] = {h: [] for h in (0, *names)}
        for name, holder in zip(names, holders):
            inside[holder].append(name)
        found: List[int] = list(inside[0])
        for x in found:
            found += inside[x]
        if len(found) == n:         # everything can be reached from outside, so nothing holds itself
            yield nested(inside)


@lru_cache(None)
def triangles() -> FrozenSet[Tuple[str, str, str]]:
    """The marks a triangle may carry: 16 of the 27, the numbered terms of System 3."""
    return frozenset(tuple(marks(t).values()) for t in numbered(3))


def allowed(on: Marks) -> bool:
    """Whether marks on the edges make a term. Only the triangles are looked at."""
    names = sorted({n for pair in on for n in pair})
    return all((on[a, b], on[a, c], on[b, c]) in triangles() for a, b, c in combinations(names, 3))


# --- the System below -------------------------------------------------------------------------

def without(term: Term, n: int) -> Term:
    """Rub out centre n. What it held is left where it stood."""
    out: List[Centre] = []
    for c in term:
        out += without(c.inside, n) if c.n == n else [Centre(c.n, without(c.inside, n))]
    return tuple(out)


@lru_cache(None)
def below(m: int) -> Tuple[Tuple[int, int], ...]:
    """The terms on the faces opposite each centre of term m, as (Matula number, how many of the faces)."""
    found: Counter = Counter()
    for p, times in prime_factorization(m) if m > 1 else []:
        held_by_p, beside = prime_index(p), m // p
        found[beside * held_by_p] += times
        for x, k in below(held_by_p):
            found[beside * nth_prime(x)] += times * k
    return tuple(sorted(found.items()))


# --- the cube ---------------------------------------------------------------------------------

Change = Tuple[Face, Face]


def changes(term: Term) -> Dict[int, Change]:
    """For each centre, what it holds without itself and with itself: one step along one side of the n-cube."""
    return {n: (f - {n}, f) for n, f in held(term).items()}


def opposite(change: Change, everything: Face) -> Change:
    """The change on the far side of the cube, where every mark is reversed."""
    before, after = change
    return everything - after, everything - before


# --- in words ---------------------------------------------------------------------------------

def _listed(names: Sequence[str]) -> str:
    return names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]


def define(term: Term) -> str:
    """A term said as faces, the largest first. For Systems 4 to 10, whose centres have names."""
    faces = held(term)
    names = NAMES[len(faces)]
    said = []
    for n, f in sorted(faces.items(), key=lambda item: (-len(item[1]), item[0])):
        others = _listed([names[m] for m in sorted(f - {n})]) if len(f) > 1 else ''
        if len(f) == len(faces):
            said.append(f'{names[n]} holds the whole.')
        elif len(f) == 2:
            said.append(f'{names[n]} holds the edge to {others}.')
        elif len(f) > 2:
            said.append(f'{names[n]} holds the {WORDS[len(f) - 1]} it makes with {others}.')
    alone = [names[n] for n, f in sorted(faces.items()) if len(f) == 1]
    said.append(f"{_listed(alone)} {'hold only themselves' if len(alone) > 1 else 'holds only itself'}.")
    return ' '.join(said)


TERMS: Dict[str, Tuple[Term, str]] = {
    **{f'T{k}': (parse(SYSTEM_4[k]), FUNCTION[k]) for k in range(9, 0, -1)},
    **{e.code: (e.term, e.name) for e in (*SYSTEM_5_ENTRIES, *SYSTEM_6_ENTRIES)},
    **{e.code: (e.term, title(e)) for e in (*SYSTEM_7_ENTRIES, *SYSTEM_8_ENTRIES, *SYSTEM_9_ENTRIES, *SYSTEM_10_ENTRIES)}}
CODES: Dict[int, str] = {**{matula(parse(text)): f'S3-{k}' for k, text in SYSTEM_3.items()},
                         **{matula(t): code for code, (t, _) in TERMS.items()}}


def smaller(term: Term) -> str:
    """The terms of the System below on its faces, by code."""
    return ', '.join(f'{CODES[m]} ×{k}' if k > 1 else CODES[m] for m, k in below(matula(term)))


def ties(entries: Sequence[Term]) -> List[Set[int]]:
    """The terms whose signatures are the same, as sets of Matula numbers."""
    found: Dict[Tuple[int, ...], Set[int]] = {}
    for t in entries:
        found.setdefault(signature(t), set()).add(matula(t))
    return [s for s in found.values() if len(s) > 1]


def show(code: str) -> None:
    t, name = TERMS[code]
    print(f"{code}  {name}\n  {' '.join(f'{x}{k}' for x, k in zip(LETTERS, signature(t)))}   {define(t)}\n  on its faces: {smaller(t)}")


def main() -> None:
    if '--page' in sys.argv:
        from .faces_page import page
        path = Path(__file__).resolve().parent.parent / 'docs' / 'FACES.md'
        path.write_text(page(), encoding='utf-8')
        print(path.name)
        return
    codes = sys.argv[1:] or [f'T{k}' for k in range(9, 0, -1)]
    unknown = [c for c in codes if c not in TERMS]
    if unknown:
        sys.exit(f"no term has the code {', '.join(unknown)}")
    for code in codes:
        show(code)


if __name__ == '__main__':
    main()
