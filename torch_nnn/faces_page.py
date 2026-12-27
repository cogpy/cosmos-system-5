"""Writes docs/FACES.md. Use python3 -m torch_nnn.faces --page."""

from math import comb

from .faces import CODES, LETTERS, ROLE_3, SYSTEM_3, TERMS, below, define, numbered, signature, smaller, ties, triangles
from .flips import terms
from .interfaces import matula, parse
from .system5_terms import ENTRIES as SYSTEM_5_ENTRIES
from .system6_terms import ENTRIES as SYSTEM_6_ENTRIES

ROWS = ['void', 'nest', 'vert', 'edge', 'face', 'cell', 'hype', 'meta']
SHAPES = ['the void', 'a point', 'a dipole', 'a trigon', 'a tetrahedron', 'a pentachoron', 'a hexatheron', 'a heptametron']

INTRO = '''# The terms on the simplex

System n has n centres. Put them on the corners of a simplex, and every set of centres is one of its faces, from the void with no corners to the whole with all of them:

<<ROWS>>

System n is bounded by n faces, and each of those is the shape of the System before: a tetrahedron by 4 triangles, a pentachoron by 5 tetrahedra. From System 2 to System 6 the names count them. So every System is made of the ones below it, sharing their faces, and this page uses that to define the terms.

## Each centre holds a face

A centre holds itself and everything inside it. That is a set of centres, so it is a face, and **a term is a choice of one face for each centre**. Any two of them are nested or have nothing in common.

![The nine terms of System 4 on tetrahedra](figures/term-faces.svg)

<<FOUR>>

The second column counts the centres that hold a vertex, an edge, a face and the cell. It is different for all nine terms. These are the expressive forms. In the regenerative mode Idea and Knowledge change places.

The kinds can be read from the faces. A term is closed when one centre holds the whole. Otherwise the outermost faces divide the corners between them, and it is open if one of those is a single corner and a bridge if none is.

## Edges and triangles are enough

An edge joins two centres. There a term says one of three things: the first is inside the second, the second is inside the first, or they are apart. These are the terms of System 2, the first of them in both directions.

A triangle joins three centres, and not every set of marks on its edges makes sense. If a is inside b and b is inside c, then a must be inside c. Of the 27 ways to mark a triangle <<GOOD>> are allowed, and those are the numbered terms of System 3.

> **Marks on the edges make a term exactly when every triangle is a term of System 3.** Tetrahedra and larger faces add no rule of their own.

The reason is that "inside" has only three rules, and none of them speaks of more than three centres:

1. Two centres are not each inside the other.
2. What is inside something inside c is inside c.
3. If a is inside both b and c, then one of b and c is inside the other.

The numbers agree:

<<LAW>>

So vertices, edges and triangles carry the whole of every System, and System 3 is the last one with anything new to say about what a term is.

## Each System from the one below

Rub out one centre and leave what it held where it stood. What remains is a term of the System below, on the face opposite that centre. A System 4 term has four of these:

<<BELOW>>

**These smaller terms identify the term.** From System 3 to System 8, no two terms have the same ones. That is checked for each of those Systems, not proved for all. From System 4 on it is enough to know which smaller terms appear, without how often. It fails only in System 2, where both terms leave a single centre on each corner.

Counting faces does nearly as well, but not quite. <<TIES>>

**The shapes carry over and the names do not.** Campbell calls Terms 1 to 4 of System 3 discretion, means, goal and consequence. In System 4 he calls Term 3 the goal, but all four of its faces are the means. So a face shows how a term is built from smaller ones. It does not show what the term is for.

## The cube

Write a face as n marks, one for each corner, on or off. There are 2ⁿ patterns, the corners of an n-cube. For System 6 that is 1 + 6 + 15 + 20 + 15 + 6 + 1 = 64. A centre joining a face turns one mark on, which is a step along one side of the cube. There are n · 2ⁿ⁻¹ such steps, 192 for System 6.

**A term picks one step in each of the n directions:** for every centre, from what it holds without itself to what it holds with itself.

**A flip swaps one step for the opposite one,** on the far side of the cube with every mark reversed. The other centres keep theirs. This is why the flips of [`FLIPS.md`](FLIPS.md) come back after two turns, and why a flip trades a vertex for the whole, and an edge for a face with one corner fewer than the whole: the two always have n + 1 corners between them and share only the centre that turns.

The DNA 384 table has the same frame: 64 conditions of six marks and 192 pairs that differ in one. That makes a term of System 6 a choice of six of its pairs, one for each mark. It is a match of structure. It does not say what a codon has to do with a term.

## Systems 5 to 9

`python3 -m torch_nnn.faces 6T4-2-2` defines any term of Systems 4 to 10 in the same way. All of them are written out for [System 7](SYSTEM7_TERMS.md), [System 8](SYSTEM8_TERMS.md), [System 9](SYSTEM9_TERMS.md) and [System 10](SYSTEM10_TERMS.md). For System 5:

<<FIVE>>
'''


def rows() -> str:
    letters = LETTERS[:7]
    head = ['| System | n | ' + ' | '.join(letters) + ' | Named | Shape |', '|---:|---:|' + '---:|' * len(letters) + '---|---|']
    for n in range(8):
        cells = [str(comb(n, k)) if k <= n else '' for k in range(len(letters) + 1)]
        head.append(f"| {n} | {' | '.join(cells)} | {n}-{ROWS[n]} | {SHAPES[n]} |")
    return '\n'.join(head)


def defined(codes) -> str:
    n = len(signature(TERMS[codes[0]][0]))
    out = [f"| Term | {' '.join(LETTERS[:n])} | Which face each centre holds |", '|---|---|---|']
    for code in codes:
        t, name = TERMS[code]
        out.append(f"| **{code}** {name} | {' '.join(map(str, signature(t)))} | {define(t)} |")
    return '\n'.join(out)


def law() -> str:
    out = ['| System | Edges | Ways to mark them | With every triangle allowed | Numbered terms |', '|---:|---:|---:|---:|---:|']
    from itertools import product

    from .faces import allowed, marks
    for n in (3, 4, 5):
        found = [marks(t) for t in numbered(n)]
        pairs = list(found[0])
        good = {ways for ways in product('<>|', repeat=len(pairs)) if allowed(dict(zip(pairs, ways)))}
        assert good == {tuple(m.values()) for m in found}
        out.append(f'| {n} | {len(pairs)} | {3 ** len(pairs):,} | {len(good):,} | {len(found):,} |')
    return '\n'.join(out)


def faces_of_four() -> str:
    out = ['| Term | Discretion (1) | Means (2) | Goal (3) | Consequence (4) |', '|---|---:|---:|---:|---:|']
    assert list(ROLE_3.values()) == ['discretion', 'means', 'goal', 'consequence']
    numbers = {k: matula(parse(text)) for k, text in SYSTEM_3.items()}
    for k in range(9, 0, -1):
        on = dict(below(matula(TERMS[f'T{k}'][0])))
        assert sum(on.values()) == 4 and set(on) <= set(numbers.values())
        out.append(f"| T{k} {TERMS[f'T{k}'][1]} | " + ' | '.join(str(on.get(numbers[j], '')) for j in (1, 2, 3, 4)) + ' |')
    return '\n'.join(out)


def told_apart() -> str:
    for n in range(3, 9):
        found = [below(m) for m in terms(n)]
        assert len(set(found)) == len(found)
        assert n == 3 or len({frozenset(m for m, _ in f) for f in found}) == len(found)
    pairs = {n: [' and '.join(sorted(CODES[m] for m in s)) for s in ties([e.term for e in entries])]
             for n, entries in ((5, SYSTEM_5_ENTRIES), (6, SYSTEM_6_ENTRIES))}
    five, six = pairs[5], pairs[6]
    assert len(five) == 1 and len(six) == 4
    a, b = five[0].split(' and ')
    return (f'In System 5 {five[0]} have the same counts, and in System 6 four pairs do: {"; ".join(six)}. '
            f'Their faces tell them apart: {a} has {smaller(TERMS[a][0])}, and {b} has {smaller(TERMS[b][0])}.')


def page() -> str:
    parts = {
        'ROWS': rows(), 'FOUR': defined([f'T{k}' for k in range(9, 0, -1)]), 'GOOD': len(triangles()), 'LAW': law(),
        'BELOW': faces_of_four(), 'TIES': told_apart(), 'FIVE': defined([e.code for e in SYSTEM_5_ENTRIES])}
    text = INTRO
    for key, value in parts.items():
        text = text.replace(f'<<{key}>>', str(value))
    assert '<<' not in text
    return text
