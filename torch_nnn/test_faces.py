"""python -m unittest torch_nnn.test_faces"""

import unittest
from itertools import product
from math import comb
from pathlib import Path

from .algebra import kind
from .faces import (
    SYSTEM_3, TERMS, allowed, below, changes, define, from_faces, held, marks, numbered, opposite, signature, ties, triangles,
    without,
)
from .faces_page import page
from .flips import settled, terms, turn
from .interfaces import centres, matula, parse
from .system5_terms import ENTRIES as SYSTEM_5_ENTRIES
from .system6_terms import ENTRIES as SYSTEM_6_ENTRIES
from .system7_terms import ENTRIES as SYSTEM_7_ENTRIES
from .system8_terms import ENTRIES as SYSTEM_8_ENTRIES
from .system9_terms import ENTRIES as SYSTEM_9_ENTRIES

ROOT = Path(__file__).resolve().parent.parent


class TestFaces(unittest.TestCase):
    def test_the_nine_terms(self):
        found = {f'T{k}': ''.join(map(str, signature(TERMS[f'T{k}'][0]))) for k in range(1, 10)}
        self.assertEqual(found, {'T9': '1111', 'T8': '2101', 'T7': '2011', 'T6': '3001', 'T5': '2110', 'T4': '3010',
                                 'T3': '2200', 'T2': '3100', 'T1': '4000'})
        self.assertEqual(held(TERMS['T8'][0]), {1: {1}, 2: {1, 2, 3, 4}, 3: {3, 4}, 4: {4}})

    def test_the_faces_are_the_term(self):
        for n in range(1, 6):
            for t in numbered(n):
                self.assertEqual(from_faces(held(t)), settled(t))

    def test_kind_from_the_faces(self):
        for n in (4, 5):
            for t in numbered(n):
                faces = list(held(t).values())
                outer = [f for f in faces if not any(f < g for g in faces)]
                self.assertEqual(sum(map(len, outer)), n)
                self.assertEqual(kind(matula(t)), 'closed' if len(outer) == 1 else 'open' if min(map(len, outer)) == 1 else 'bridge')

    def test_definitions(self):
        self.assertEqual(define(TERMS['T7'][0]), 'Idea holds the whole. Knowledge holds the face it makes with Routine and Form. '
                                                 'Routine and Form hold only themselves.')
        self.assertEqual(len({define(t) for t, _ in TERMS.values()}), 9 + 20 + 48 + 115 + 286 + 719 + 1842)


class TestLaw(unittest.TestCase):
    def test_numbered_terms(self):
        self.assertEqual([sum(1 for _ in numbered(n)) for n in range(1, 6)], [(n + 1) ** (n - 1) for n in range(1, 6)])

    def test_triangles_are_enough(self):
        self.assertEqual(len(triangles()), 16)
        for n in (4, 5):
            terms_marks = {tuple(marks(t).values()) for t in numbered(n)}
            pairs = list(marks(next(numbered(n))))
            self.assertEqual({w for w in product('<>|', repeat=len(pairs)) if allowed(dict(zip(pairs, w)))}, terms_marks)

    def test_a_triangle_that_makes_no_sense(self):
        self.assertFalse(allowed({(1, 2): '<', (1, 3): '|', (2, 3): '<'}))     # 1 in 2 and 2 in 3, but 1 not in 3
        self.assertTrue(allowed({(1, 2): '<', (1, 3): '<', (2, 3): '<'}))


class TestBelow(unittest.TestCase):
    def test_rubbing_out_agrees_on_numbers_and_on_centres(self):
        for n in range(1, 6):
            for t in numbered(n):
                found = sorted(matula(without(t, c.n)) for c in centres(t))
                self.assertEqual(found, sorted(m for m, k in below(matula(t)) for _ in range(k)))

    def test_a_smaller_term_has_the_faces_that_are_left(self):
        for t, _ in TERMS.values():
            for c in centres(t):
                self.assertEqual(held(without(t, c.n)), {n: f - {c.n} for n, f in held(t).items() if n != c.n})

    def test_smaller_terms_tell_terms_apart(self):
        self.assertEqual(len({below(m) for m in terms(2)}), 1)
        for n in range(3, 9):
            self.assertEqual(len({below(m) for m in terms(n)}), len(terms(n)))

    def test_system_4_from_system_3(self):
        number = {k: matula(parse(text)) for k, text in SYSTEM_3.items()}
        self.assertEqual(below(matula(TERMS['T9'][0])), ((number[1], 4),))
        self.assertEqual(below(matula(TERMS['T3'][0])), ((number[2], 4),))
        self.assertEqual(below(matula(TERMS['T1'][0])), ((number[4], 4),))

    def test_ties(self):
        entries = (SYSTEM_5_ENTRIES, SYSTEM_6_ENTRIES, SYSTEM_7_ENTRIES, SYSTEM_8_ENTRIES, SYSTEM_9_ENTRIES)
        self.assertEqual([len(ties([e.term for e in x])) for x in entries], [1, 4, 17, 54, 160])


class TestCube(unittest.TestCase):
    def test_one_step_in_each_direction(self):
        for t, _ in TERMS.values():
            for n, (before, after) in changes(t).items():
                self.assertEqual(after - before, {n})
        self.assertEqual(sum(comb(6, k) for k in range(7)), 64)
        self.assertEqual(sum(k * comb(6, k) for k in range(7)), 192)

    def test_a_flip_is_the_opposite_step(self):
        """For every flip of every numbered term up to System 5, and of the 48 terms of System 6."""
        every = [t for n in range(1, 6) for t in numbered(n)] + [e.term for e in SYSTEM_6_ENTRIES]
        for t in every:
            whole = frozenset(c.n for c in centres(t))
            was = changes(t)
            for c in t:
                now = changes(turn(t, c.n))
                self.assertEqual(now, {**was, c.n: opposite(was[c.n], whole)})
                self.assertEqual((was[c.n][1] & now[c.n][1], was[c.n][1] | now[c.n][1]), ({c.n}, whole))


class TestPage(unittest.TestCase):
    def test_page_is_current(self):
        self.assertEqual(page(), (ROOT / 'docs' / 'FACES.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
