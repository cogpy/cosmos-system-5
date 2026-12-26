"""
The terms of any System as OpenCog Atomese.

    python3 -m torch_nnn.atomese 6 > atomspace/system6_terms.scm

One rooted tree is one ConceptNode "matula:<M>". Around it go its Matula number, its
bracket form, the exponents of M's primes, the partition its branches make, and the
free tree it is a rooting of.

The atoms count nodes, and Campbell counts centres. The root is a node but not a
centre, so System n is "system-order-<n+1>": System 6 is order 7, with 48 terms.

After these come the code and name of each term of Systems 5 and 6, from
docs/SYSTEM5_TERMS.md and docs/SYSTEM6_TERMS.md, and last the flips, from docs/FLIPS.md.
"flips-to" says that turning one circle of the first term inside out gives the second. The
number is the circle, as a prime factor of the first term's Matula number. A flip can be
undone, so each one is written both ways.

The rest is in the format of nestor_matula_atomspace.py. For orders 1 to 6 this writes the
same atoms in the same order as its output, less that file's closing block of
R_CS / R_SA / R_AC balances and drift, which does not come from the trees. A whole file
also leaves out the one truth value in that format, (stv 1 1) on the summary. The current
AtomSpace has no truth values, and stops reading at the word stv.
"""

import sys
from collections import defaultdict
from typing import Dict, Iterator, List, Tuple

from . import system5_terms, system6_terms
from .flips import flips, terms
from .interfaces import matula
from .matula import MatulaNode, enumerate_matula_trees, nth_prime, prime_factorization, prime_index

Partition = Tuple[int, ...]
CERTAIN = ' (stv 1.000000 1.000000)'


# --- the mathematics ------------------------------------------------------------

def brackets(node: MatulaNode) -> str:
    """One pair of brackets per node, deepest branches first."""
    return '(' + ''.join(sorted(brackets(c) for c in node.children)) + ')'


def size(node: MatulaNode) -> int:
    return 1 + sum(size(c) for c in node.children)


def branches(node: MatulaNode) -> Partition:
    """The sizes of the root's branches, largest first: a partition of the centres."""
    return tuple(sorted((size(c) for c in node.children), reverse=True))


def partitions(n: int, largest: int = 0) -> Iterator[Partition]:
    """Partitions of n, largest part first, in descending order."""
    if n == 0:
        yield ()
    for part in range(min(n, largest or n), 0, -1):
        for rest in partitions(n - part, part):
            yield (part,) + rest


def refinements(p: Partition) -> List[Partition]:
    """The partitions made by splitting one part in two."""
    return sorted({tuple(sorted(p[:i] + p[i + 1:] + (a, part - a), reverse=True))
                   for i, part in enumerate(p) for a in range(1, part)})


def exponents(m: int) -> List[int]:
    """The exponents of 2, 3, 5, ... in m, up to its largest prime."""
    found = {prime_index(p): e for p, e in prime_factorization(m)}
    return [found.get(k, 0) for k in range(1, max(found, default=0) + 1)]


def rootings(root: MatulaNode) -> List[int]:
    """Matula numbers of the same free tree rooted at each of its nodes in turn."""
    near: Dict[int, List[int]] = defaultdict(list)

    def visit(node: MatulaNode, parent: int = 0) -> None:
        me = len(near) + 1
        near[me] = [parent] if parent else []
        if parent:
            near[parent].append(me)
        for c in node.children:
            visit(c, me)

    def number(at: int, came_from: int) -> int:
        product = 1
        for w in near[at]:
            if w != came_from:
                product *= nth_prime(number(w, at))
        return product

    visit(root)
    return [number(v, 0) for v in near]


# --- the atoms ------------------------------------------------------------------

def concept(name: str) -> str:
    return f'(ConceptNode "{name}")'


def link(kind: str, a: str, b: str) -> str:
    return f'({kind} {concept(a)} {concept(b)})'


def evaluation(predicate: str, first: str, *rest: object, stv: str = '') -> str:
    """Strings become ConceptNodes and integers NumberNodes."""
    args = ' '.join([concept(first)] + [concept(x) if isinstance(x, str) else f'(NumberNode {x})' for x in rest])
    return f'(EvaluationLink{stv}\n  (PredicateNode "{predicate}")\n  (ListLink {args}))'


def order_atoms(nodes: int) -> List[str]:
    """Every atom for the rooted trees with this many nodes."""
    order, centres = f'system-order-{nodes}', nodes - 1
    named = {p: 'nestor:' + ('-'.join(map(str, p)) or '0') for p in partitions(centres)}
    trees = sorted(enumerate_matula_trees(nodes), key=lambda t: t.matula)
    out = [link('InheritanceLink', order, 'A000081-system-strata'), link('MemberLink', order, 'structural-self')]
    for p, name in named.items():
        largest = max(p, default=0)
        out += [link('InheritanceLink', name, f'nestor-dag-mass-{centres}'), link('MemberLink', name, order),
                evaluation('nestor-dim-signature', name, centres, len(p), largest, centres - len(p), max(len(p) - 1, 0))]
    for p in sorted(named):
        out += [evaluation('nestor-split-refines', named[p], named[q]) for q in refinements(p)]
    free = set()
    for t in trees:
        me, orbit = f'matula:{t.matula}', f'free-tree:n{nodes}:minM{min(rootings(t.root))}'
        if orbit not in free:
            free.add(orbit)
            out += [link('InheritanceLink', orbit, f'A000055-order-{nodes}'), link('MemberLink', orbit, order)]
        out += [link('InheritanceLink', me, f'A000081-order-{nodes}'),
                evaluation('has-matula-number', me, t.matula), evaluation('has-bracket-form', me, brackets(t.root)),
                evaluation('nestor-fiber-of', me, named[branches(t.root)]), evaluation('otter-quotient-orbit', me, orbit)]
        if t.matula > 1:
            out.append(evaluation('matula-incidence-vector', me, *exponents(t.matula)))
    out.append(evaluation('otter-order-summary', order, len(trees), len(free), len(named), stv=CERTAIN))
    return out


def title_atoms(n: int) -> List[str]:
    """The code and name of each term, for the two Systems that have them."""
    entries = {5: system5_terms.ENTRIES, 6: system6_terms.ENTRIES}.get(n, [])
    return [evaluation(predicate, f'matula:{matula(e.term)}', text)
            for e in sorted(entries, key=lambda e: matula(e.term)) for predicate, text in (('has-term-code', e.code), ('has-term-name', e.name))]


def flip_atoms(n: int) -> List[str]:
    """Each term to every other that turning one of its circles gives. Flips that give the same term are left out."""
    return [evaluation('flips-to', f'matula:{m}', f'matula:{x}', p)
            for m in sorted(terms(n)) for p, x in flips(m).items() if x != m]


def system_file(n: int) -> str:
    atoms = [a.replace(CERTAIN, '') for a in order_atoms(n + 1)] + title_atoms(n) + flip_atoms(n)
    return (f';;; The terms of Campbell\'s System {n}: rooted trees with {n + 1} nodes, so "system-order-{n + 1}".\n'
            f';;; Written by python3 -m torch_nnn.atomese {n}. {len(atoms)} atoms.\n'
            '(use-modules (opencog))\n\n' + '\n'.join(atoms) + '\n')


if __name__ == '__main__':
    sys.stdout.write(system_file(int(sys.argv[1]) if len(sys.argv) > 1 else 6))
