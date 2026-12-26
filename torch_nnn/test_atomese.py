"""python -m unittest torch_nnn.test_atomese"""

import re
import unittest
from hashlib import sha256
from pathlib import Path

from . import interfaces, system5_terms, system6_terms
from .algebra import free_trees, kind
from .atomese import brackets, branches, exponents, flip_atoms, order_atoms, partitions, refinements, rootings, system_file
from .matula import enumerate_matula_trees, nth_prime

COMMITTED = Path(__file__).parent.parent / 'atomspace' / 'system6_terms.scm'


def matula(text: str) -> int:
    """Read a bracket form back into its Matula number, without the module's own code."""
    product, depth, start = 1, 0, 1
    for i, ch in enumerate(text[1:-1], 1):
        depth += 1 if ch == '(' else -1
        if depth == 0:
            product, start = product * nth_prime(matula(text[start:i + 1])), i + 1
    return product


def inner(text: str) -> list:
    """The bracket forms directly inside one."""
    found, depth, start = [], 0, 1
    for i, ch in enumerate(text[1:-1], 1):
        depth += 1 if ch == '(' else -1
        if depth == 0:
            found.append(text[start:i + 1])
            start = i + 1
    return found


def circle_holds(p: int) -> int:
    """What the circle p holds: its place among the primes."""
    return next(k for k in range(1, p + 1) if nth_prime(k) == p)


class Atomese(unittest.TestCase):
    def test_orders_1_to_6_match_the_original_exporter(self):
        # nestor_matula_system6.scm, from its first atom up to the balances at its end
        text = '\n'.join(a for n in range(1, 7) for a in order_atoms(n)) + '\n'
        self.assertEqual(sha256(text.encode()).hexdigest(),
                         '8a3943005a3fc1babdd0bcd26b8c1d9ad34bf15f72b741cd9721de9498902eb0')

    def test_the_committed_file_is_current(self):
        self.assertEqual(COMMITTED.read_text(), system_file(6))
        self.assertNotIn('stv', COMMITTED.read_text())      # the current AtomSpace cannot read it

    def test_system_6_has_its_48_terms(self):
        text = system_file(6)
        forms = dict(re.findall(r'has-bracket-form"\)\s+\(ListLink \(ConceptNode "matula:(\d+)"\) \(ConceptNode "([()]+)"\)', text))
        self.assertEqual({int(m) for m in forms}, {t.matula for t in enumerate_matula_trees(7)})
        self.assertEqual(len(forms), 48)
        for m, form in forms.items():
            self.assertEqual((matula(form), form.count('(')), (int(m), 7))
        self.assertIn('(ConceptNode "system-order-7") (NumberNode 48) (NumberNode 11) (NumberNode 11)', text)

    def test_every_named_term_carries_its_code_and_name(self):
        for n, entries in ((5, system5_terms.ENTRIES), (6, system6_terms.ENTRIES)):
            text = system_file(n)
            self.assertEqual(text.count('has-term-code'), len(entries))
            for e in entries:
                own = f'(ListLink (ConceptNode "matula:{interfaces.matula(e.term)}") (ConceptNode "%s"))'
                self.assertIn('"has-term-code")\n  ' + own % e.code, text)
                self.assertIn('"has-term-name")\n  ' + own % e.name, text)
        self.assertNotIn('has-term', system_file(4))

    def test_flips(self):
        """37 flips written both ways, read back from the file and checked against its own bracket forms."""
        text = system_file(6)
        forms = dict(re.findall(r'has-bracket-form"\)\s+\(ListLink \(ConceptNode "matula:(\d+)"\) \(ConceptNode "([()]+)"\)', text))
        orbit = dict(re.findall(r'otter-quotient-orbit"\)\s+\(ListLink \(ConceptNode "matula:(\d+)"\) \(ConceptNode "([^"]+)"\)', text))
        found = re.findall(r'"flips-to"\)\s+\(ListLink \(ConceptNode "matula:(\d+)"\) \(ConceptNode "matula:(\d+)"\) \(NumberNode (\d+)\)', text)
        self.assertEqual((len(found), text.count('flips-to')), (74, 74))
        ways = {(a, b) for a, b, _ in found}
        self.assertEqual(ways, {(b, a) for a, b in ways})
        for a, b, circle in found:
            self.assertEqual(orbit[a], orbit[b])
            held = next(c for c in inner(forms[a]) if matula(c) == circle_holds(int(circle)))
            rest = inner(forms[a])
            rest.remove(held)
            self.assertEqual(matula('(' + ''.join(inner(held)) + '(' + ''.join(rest) + '))'), int(b))
        near = {m: {b for a, b in ways if a == m} for m in forms}
        for m in forms:         # following the links reaches the whole of its free tree and nothing else
            reached = [m]
            for x in reached:
                reached += [y for y in near[x] if y not in reached]
            self.assertEqual(set(reached), {x for x in forms if orbit[x] == orbit[m]})

    def test_a_flip_that_changes_nothing_is_left_out(self):
        self.assertEqual(len(flip_atoms(5)), 2 * 14)
        self.assertEqual(flip_atoms(1), [])

    def test_exponents_rebuild_the_number(self):
        for t in enumerate_matula_trees(7):
            product = 1
            for k, e in enumerate(exponents(t.matula), 1):
                product *= nth_prime(k) ** e
            self.assertEqual(product, t.matula)

    def test_rootings_group_the_trees_into_free_trees(self):
        for n in range(1, 8):
            trees = list(enumerate_matula_trees(n))
            groups = {frozenset(rootings(t.root)) for t in trees}
            self.assertEqual(sorted(m for g in groups for m in g), sorted(t.matula for t in trees))
            self.assertEqual(len(groups), free_trees(n)[n])

    def test_the_partition_shows_the_kind(self):
        for t in enumerate_matula_trees(7):
            p = branches(t.root)
            self.assertEqual(sum(p), 6)
            self.assertEqual(kind(t.matula), 'closed' if len(p) == 1 else 'open' if 1 in p else 'bridge')

    def test_partitions_and_refinements(self):
        self.assertEqual(list(partitions(4)), [(4,), (3, 1), (2, 2), (2, 1, 1), (1, 1, 1, 1)])
        self.assertEqual(refinements((3, 2)), [(2, 2, 1), (3, 1, 1)])
        self.assertEqual(refinements((1, 1)), [])

    def test_brackets(self):
        self.assertEqual([brackets(t.root) for t in sorted(enumerate_matula_trees(4), key=lambda t: t.matula)],
                         ['(((())))', '((())())', '((()()))', '(()()())'])


if __name__ == '__main__':
    unittest.main()
