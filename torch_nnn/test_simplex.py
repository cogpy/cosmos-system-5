"""python -m unittest torch_nnn.test_simplex"""

import unittest
from itertools import combinations, permutations

from .algebra import UNITS, address, bridges, kind, trees
from .matula import enumerate_matula_trees, nth_prime
from .simplex import (
    CORNERS, CYCLE, DIMENSIONS, TERMS, edge, faces, named, opposite, rotations, splits, stages, term, tri_mensions,
    turn, ways,
)

FORM, EMPTINESS = frozenset((1, 2, 5)), frozenset((4, 7, 8))


def times(a, b):
    """Product of quaternions given as (1, i, j, k) coordinates."""
    (a0, a1, a2, a3), (b0, b1, b2, b3) = a, b
    return (a0*b0 - a1*b1 - a2*b2 - a3*b3, a0*b1 + a1*b0 + a2*b3 - a3*b2,
            a0*b2 - a1*b3 + a2*b0 + a3*b1, a0*b3 + a1*b2 - a2*b1 + a3*b0)


class AnySystem(unittest.TestCase):
    def test_splits_carry_the_open_closed_and_bridge_terms(self):
        for n in range(2, 9):
            counts = {k: sum(splits(n, k).values()) for k in ('open', 'closed', 'bridge')}
            self.assertEqual(counts, {'open': trees(n)[n], 'closed': trees(n)[n], 'bridge': bridges(n + 1)[n + 1]})

    def test_bridges_split_into_opposite_faces(self):
        self.assertEqual(splits(4, 'bridge'), {(2, 2): 1})
        self.assertEqual(splits(5, 'bridge'), {(3, 2): 2})
        self.assertEqual(splits(6, 'bridge'), {(4, 2): 4, (3, 3): 3, (2, 2, 2): 1})
        self.assertEqual([len(opposite(5, f)) for f in faces(5, 2)], [3] * 10)

    def test_ways_count_the_groupings_of_labelled_corners(self):
        def groupings(corners):
            if not corners:
                yield ()
                return
            first, rest = corners[0], corners[1:]
            for k in range(len(rest) + 1):
                for others in combinations(rest, k):
                    for tail in groupings([c for c in rest if c not in others]):
                        yield ((first,) + others,) + tail
        for n in range(1, 8):
            found = [tuple(sorted(map(len, g), reverse=True)) for g in groupings(list(range(n)))]
            self.assertEqual({s: ways(s) for s in splits(n)}, {s: found.count(s) for s in set(found)})

    def test_rotations(self):
        self.assertEqual([sum(1 for _ in rotations(n)) for n in (3, 4, 5, 6)], [3, 12, 60, 360])


class System4(unittest.TestCase):
    def test_the_units_are_the_edges(self):
        self.assertEqual({edge(u) for u in UNITS}, set(faces(4, 2)))
        for u in UNITS:
            self.assertEqual(term(*edge(u)), u)

    def test_a_dimension_is_a_pair_of_opposite_edges(self):
        for u in UNITS:
            self.assertEqual(edge(9 - u), opposite(4, edge(u)))
        self.assertEqual(len(DIMENSIONS), ways((2, 2)))

    def test_a_tri_mension_takes_one_end_of_each_dimension(self):
        one_of_each = {frozenset(t) for t in combinations(UNITS, 3) if all(len(d & set(t)) == 1 for d in DIMENSIONS)}
        self.assertEqual(set(tri_mensions()), one_of_each)

    def test_corners_multiply_to_plus_one_and_faces_to_minus_one(self):
        for t, sign in tri_mensions().items():
            shared = frozenset.intersection(*map(edge, t))
            self.assertEqual((len(shared), sign), (1, 1) if t in CORNERS else (0, -1))
            self.assertEqual(tri_mensions()[frozenset(9 - u for u in t)], -sign)

    def test_poles_are_a_corner_and_its_opposite_face(self):
        poles = {p: frozenset(u for u in UNITS if address(3, u)[2] == p) for p in ('closed', 'open')}
        self.assertEqual((tri_mensions()[poles['closed']], tri_mensions()[poles['open']]), (1, -1))

    def test_rotations_keep_corners_corners(self):
        turns = [turn(r) for r in rotations(4)]
        self.assertEqual(len({tuple(t.values()) for t in turns}), 12)
        for t in turns:
            self.assertEqual({frozenset(t[u] for u in c) for c in CORNERS}, set(CORNERS))

    def test_the_142857_cycle_turns_about_the_form_emptiness_axis(self):
        # Alternates between Campbell's two groups of three
        self.assertTrue(all((u in FORM) != (CYCLE[u] in FORM) for u in UNITS))
        self.assertEqual((tri_mensions()[FORM], tri_mensions()[EMPTINESS]), (1, -1))
        twice = {u: CYCLE[CYCLE[u]] for u in UNITS}
        self.assertEqual({u: CYCLE[twice[u]] for u in UNITS}, {u: 9 - u for u in UNITS})
        # Two steps are a rotation, and Form is the only corner it leaves in place
        self.assertIn(twice, [turn(r) for r in rotations(4)])
        self.assertEqual([c for c in CORNERS if {twice[u] for u in c} == c], [FORM])
        # One step is not: it carries corners to faces
        self.assertNotIn(CYCLE, [turn(r) for r in permutations(range(4))])

    def test_the_particular_sets_always_fill_a_tri_mension(self):
        self.assertEqual([frozenset(s) for s in stages()], [EMPTINESS, FORM] * 6)
        self.assertEqual([s[0] for s in stages()], [8, 5, 7, 1, 4, 2] * 2)

    def test_numbered_terms_are_the_nine_trees(self):
        self.assertEqual(sorted(TERMS.values()), sorted(t.matula for t in enumerate_matula_trees(5)))
        kinds = {k: {n for n, m in TERMS.items() if kind(m) == k} for k in ('closed', 'open', 'bridge')}
        self.assertEqual(kinds, {'closed': {9, 8, 7, 6}, 'open': {5, 4, 2, 1}, 'bridge': {3}})
        # Closed and open copies of the same System 3 term
        number = {m: n for n, m in TERMS.items()}
        self.assertEqual([(number[nth_prime(x)], number[2 * x]) for x in (5, 6, 7, 8)], [(9, 5), (8, 2), (7, 4), (6, 1)])

    def test_keeping_one_dimension_leaves_eight_symmetries(self):
        for d in DIMENSIONS:
            pair = {edge(u) for u in d}
            kept = [p for p in permutations(range(4)) if {frozenset(p[c] for c in e) for e in pair} == pair]
            self.assertEqual(len(kept), 8)

    def test_named_corners(self):
        self.assertEqual(named('abcd')[1], ('a', 'b'))
        self.assertEqual(set(named('abcd')[1]) & set(named('abcd')[8]), set())
        with self.assertRaises(ValueError):
            named('abca')


class TriMensionRule(unittest.TestCase):
    """pq = -r, qr = -p, rp = -q taken literally."""

    def test_mod_9_it_leaves_only_signs(self):
        solutions = [(p, q, r) for p in UNITS for q in UNITS for r in UNITS
                     if (p*q + r) % 9 == (q*r + p) % 9 == (r*p + q) % 9 == 0]
        self.assertEqual({x for s in solutions for x in s}, {1, 8})

    def test_quaternions_satisfy_it(self):
        p, q, r = (0, -1, 0, 0), (0, 0, -1, 0), (0, 0, 0, -1)
        for a, b, c in ((p, q, r), (q, r, p), (r, p, q)):
            self.assertEqual(times(a, b), tuple(-x for x in c))


if __name__ == '__main__':
    unittest.main()
