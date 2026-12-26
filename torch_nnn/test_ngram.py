"""python -m unittest torch_nnn.test_ngram"""

import unittest

from .ngram import cycles, di_mensions, divisor, hands, informing, point, remainder_cycles, tri_mensions
from .simplex import CYCLE, DIMENSIONS, stages
from .simplex import tri_mensions as products

FORM, EMPTINESS = frozenset((1, 2, 5)), frozenset((4, 7, 8))


def long_division(a, d, base, places):
    digits = []
    for _ in range(places):
        q, a = divmod(a * base, d)
        digits.append(q)
    return digits


class AnyN(unittest.TestCase):
    def test_the_points_split_into_still_and_moving(self):
        for n in range(2, 30):
            moving = [p for c in cycles(n) for p in c]
            self.assertEqual(len(moving), n * n - n)
            self.assertEqual(sorted(moving + informing(n)), list(range(1, n * n + 1)))

    def test_they_are_the_digits_of_long_division(self):
        for n in range(2, 12):
            base = n * n + 1
            for k in range(1, n):
                self.assertEqual(long_division(k, n, base, 5), [informing(n)[k - 1]] * 5)
            for rs, points in zip(remainder_cycles(n), cycles(n)):
                self.assertEqual(long_division(rs[0], divisor(n), base, 2 * len(rs)), list(points) * 2)

    def test_cycles_have_six_steps_but_for_one_of_two(self):
        for n in range(2, 60):
            self.assertEqual(pow(n, 3, divisor(n)), divisor(n) - 1)
            short = [c for c in cycles(n) if len(c) != 6]
            self.assertEqual([len(c) for c in short], [2] if n % 3 == 2 else [])

    def test_di_mensions_mirror_and_tri_mensions_add_to_zero(self):
        for n in range(3, 30):
            m = divisor(n)
            for rs, points in zip(remainder_cycles(n), cycles(n)):
                self.assertTrue(all(sum(d) == n * n for d in di_mensions(points)))
                if len(rs) == 6:
                    self.assertEqual([sum(t) % m for t in tri_mensions(rs)], [0, 0])
                    self.assertEqual({sum(t) % (n * n) for t in tri_mensions(points)}, {1, n * n - 1})

    def test_andersens_table(self):
        table = {
            4: [(1, 5, 3, 15, 11, 13), (2, 10, 7, 14, 6, 9)],
            5: [(1, 6, 4, 24, 19, 21), (2, 12, 9, 23, 13, 16), (3, 18, 14, 22, 7, 11), (8, 17)],
            7: [(1, 8, 6, 48, 41, 43), (2, 16, 13, 47, 33, 36), (3, 24, 20, 46, 25, 29), (4, 32, 27, 45, 17, 22),
                (5, 40, 34, 44, 9, 15), (10, 23, 12, 39, 26, 37), (11, 31, 19, 38, 18, 30)],
        }
        for n, rows in table.items():
            self.assertEqual(cycles(n), rows)

    def test_a_short_cycle_has_no_tri_mensions(self):
        with self.assertRaises(ValueError):
            tri_mensions((8, 17))


class System4(unittest.TestCase):
    cycle = cycles(3)[0]

    def test_n_3_is_campbells_cycle(self):
        self.assertEqual(informing(3), [3, 6, 9])
        self.assertEqual(cycles(3), [(1, 4, 2, 8, 5, 7)])
        self.assertEqual({p: CYCLE[p] for p in self.cycle}, dict(zip(self.cycle, self.cycle[1:] + self.cycle[:1])))

    def test_its_parts_are_those_of_the_tetrahedron(self):
        self.assertEqual(set(di_mensions(self.cycle)), set(DIMENSIONS))
        self.assertEqual(tri_mensions(self.cycle), (FORM, EMPTINESS))
        self.assertEqual([products()[t] for t in (FORM, EMPTINESS)], [1, -1])

    def test_only_two_of_the_eight_tri_mensions_add_to_zero(self):
        remainder = {point(3, r): r for r in range(1, 7)}
        self.assertEqual({t for t in products() if sum(remainder[p] for p in t) % 7 == 0}, {FORM, EMPTINESS})

    def test_three_hands_fill_form_and_emptiness_in_turn(self):
        seen = [frozenset(h) for h in hands(self.cycle)]
        self.assertEqual(seen, [FORM, EMPTINESS] * 3)
        self.assertEqual([frozenset(s) for s in stages()], [EMPTINESS, FORM] * 6)
        for h in hands(self.cycle, apart=3, count=2):  # an odd distance mixes them
            self.assertNotIn(True, [set(h) <= t for t in (FORM, EMPTINESS)])


class FortyNine(unittest.TestCase):
    def test_7_and_42(self):
        self.assertEqual((divisor(3), divisor(divisor(3))), (7, 43))
        self.assertEqual(informing(7), [7, 14, 21, 28, 35, 42, 49])
        self.assertEqual([len(c) for c in cycles(7)], [6] * 7)
        self.assertEqual(len({t for c in cycles(7) for t in tri_mensions(c)}), 14)
        self.assertEqual(len({d for c in cycles(7) for d in di_mensions(c)}), 21)


if __name__ == '__main__':
    unittest.main()
