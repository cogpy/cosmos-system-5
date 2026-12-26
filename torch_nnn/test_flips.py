"""python -m unittest torch_nnn.test_flips"""

import unittest
from pathlib import Path

from .algebra import free_trees, kind
from .atomese import rootings
from .flips import CYCLE, FISHERMAN, flip, flips, group, groups, movers, moves, regions, renumbered, reordered, terms, turn
from .flips_page import page
from .interfaces import centres, matula, parse
from .matula import enumerate_matula_trees, nth_prime, prime_factorization, prime_index
from .system5_terms import SYSTEM_4

ROOT = Path(__file__).resolve().parent.parent
NAME = {matula(parse(text)): k for k, text in SYSTEM_4.items()}


class TestNumbers(unittest.TestCase):
    def test_flipping_back(self):
        for n in range(1, 8):
            for m in terms(n):
                for p, x in flips(m).items():
                    self.assertEqual(flip(x, nth_prime(m // p)), m)

    def test_groups_are_the_free_trees(self):
        """Against the rootings, found by walking each tree without any flips."""
        for n in range(1, 9):
            found = groups(n)
            self.assertEqual(len(found), free_trees(n + 1)[n + 1])
            self.assertEqual(sum(map(len, found)), len(terms(n)))
            by_number = {t.matula: t for t in enumerate_matula_trees(n + 1)}
            for g in found:
                self.assertEqual(set(g), set(rootings(by_number[g[0]].root)))

    def test_system_4_and_6(self):
        self.assertEqual({frozenset(NAME[m] for m in g) for g in groups(4)}, {frozenset(s) for s in ((1, 6), (3, 5, 9), (2, 4, 7, 8))})
        self.assertEqual(sorted(map(len, groups(6))), [2, 3, 3, 4, 4, 4, 4, 5, 6, 6, 7])

    def test_one_more_term_than_flips(self):
        for n in range(1, 8):
            links = moves(n)
            self.assertEqual(len(terms(n)) - len(links), len(groups(n)))
            for g in groups(n):
                self.assertEqual(sum(pair <= set(g) for pair in links), len(g) - 1)

    def test_flips_are_pairs_of_different_trees(self):
        """Otter's half of T(x)^2 - T(x^2)."""
        for n in range(1, 8):
            pairs = {frozenset((prime_index(p), m // p)) for m in terms(n) for p, _ in prime_factorization(m)}
            self.assertEqual(sum(len(x) == 2 for x in pairs), len(moves(n)))

    def test_a_lone_circle_pairs_open_with_closed(self):
        for n in range(2, 9):
            opened = [m for m in terms(n) if kind(m) == 'open']
            closed = {m for m in terms(n) if kind(m) == 'closed'}
            self.assertEqual({flip(m, 2) for m in opened}, closed)
            self.assertEqual(len(opened), len(closed))

    def test_not_a_factor(self):
        with self.assertRaises(ValueError):
            flip(14, 3)
        self.assertEqual(group(2), [2])


class TestCentres(unittest.TestCase):
    def test_turn_agrees_with_flip(self):
        for text in SYSTEM_4.values():
            term = parse(text)
            for c in term:
                self.assertEqual(matula(turn(term, c.n)), flip(matula(term), nth_prime(matula(c.inside))))
                self.assertEqual(regions(turn(term, c.n)), regions(term))
                self.assertEqual(sorted(x.n for x in centres(turn(term, c.n))), sorted(x.n for x in centres(term)))
        with self.assertRaises(ValueError):
            turn(parse('((1)2)'), 1)

    def test_transpositions_in_systems_2_and_3(self):
        for t in FISHERMAN:
            self.assertEqual(regions(turn(parse(t.before), t.named[0])), regions(parse(t.after)))
            self.assertEqual(matula(turn(parse(t.before), t.named[0])), matula(parse(t.after)), t.change)
            self.assertEqual(movers(parse(t.before), parse(t.after)), [()])

    def test_the_six_steps_of_system_4(self):
        found = {t.change: movers(parse(t.before), parse(t.after)) for t in CYCLE}
        self.assertEqual(found, {
            'T1 to T4': [(3,), (4,)], 'T4 to T2': [()], 'T2 to T8': [()],
            'T8 to T5': [(1,), (2,)], 'T5 to T7': [(3,), (4,)], 'T7 to T1': [(1,), (2,)]})
        for t in CYCLE:
            if found[t.change] == [()]:
                self.assertEqual(matula(turn(parse(t.before), t.named[0])), matula(parse(t.after)))
            elif t.named:
                self.assertLessEqual(set(t.named), {c for c, in found[t.change]})

    def test_how_much_the_pairing_means(self):
        paired, cases = renumbered()
        self.assertEqual(cases, 24 ** 6)
        self.assertEqual(cases // paired, 3888)
        self.assertEqual(reordered(), (12, 120))


class TestPage(unittest.TestCase):
    def test_page_is_current(self):
        self.assertEqual(page(), (ROOT / 'docs' / 'FLIPS.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
