"""python -m unittest torch_nnn.test_ngram"""

import unittest

from .ngram import (
    at, cycles, di_mensions, divisor, hands, informing, matrix, move, next_point, place, point, profile,
    remainder_cycles, series, side, star, tri_mensions, turn,
)
from .simplex import CORNERS, CYCLE, DIMENSIONS, edge, stages
from .simplex import tri_mensions as products

# Andersen's own table for n = 2 to 11 (2023), cycle by cycle in his order.
ANDERSEN = {
    2: '1 3',
    3: '1 4 2 8 5 7',
    4: '1 5 3 15 11 13, 2 10 7 14 6 9',
    5: '1 6 4 24 19 21, 2 12 9 23 13 16, 3 18 14 22 7 11, 8 17',
    6: '1 7 5 35 29 31, 2 14 11 34 22 25, 3 21 17 33 15 19, 4 28 23 32 8 13, 9 20 10 27 16 26',
    7: '1 8 6 48 41 43, 2 16 13 47 33 36, 3 24 20 46 25 29, 4 32 27 45 17 22, 5 40 34 44 9 15, 10 23 12 39 26 '
       '37, 11 31 19 38 18 30',
    8: '1 9 7 63 55 57, 2 18 15 62 46 49, 3 27 23 61 37 41, 4 36 31 60 28 33, 5 45 39 59 19 25, 6 54 47 58 10 '
       '17, 11 26 14 53 38 50, 12 35 22 52 29 42, 13 44 30 51 20 34, 21 43',
    9: '1 10 8 80 71 73, 2 20 17 79 61 64, 3 30 26 78 51 55, 4 40 35 77 41 46, 5 50 44 76 31 37, 6 60 53 75 21 '
       '28, 7 70 62 74 11 19, 12 29 16 69 52 65, 13 39 25 68 42 56, 14 49 34 67 32 47, 15 59 43 66 22 38, 23 48 '
       '24 58 33 57',
    10: '1 11 9 99 89 91, 2 22 19 98 78 81, 3 33 29 97 67 71, 4 44 39 96 56 61, 5 55 49 95 45 51, 6 66 59 94 34 '
       '41, 7 77 69 93 23 31, 8 88 79 92 12 21, 13 32 18 87 68 82, 14 43 28 86 57 72, 15 54 38 85 46 62, 16 65 '
       '48 84 35 52, 17 76 58 83 24 42, 25 53 27 75 47 73, 26 64 37 74 36 63',
    11: '1 12 10 120 109 111, 2 24 21 119 97 100, 3 36 32 118 85 89, 4 48 43 117 73 78, 5 60 54 116 61 67, 6 72 '
       '65 115 49 56, 7 84 76 114 37 45, 8 96 87 113 25 34, 9 108 98 112 13 23, 14 35 20 107 86 101, 15 47 31 '
       '106 74 90, 16 59 42 105 62 79, 17 71 53 104 50 68, 18 83 64 103 38 57, 19 95 75 102 26 46, 27 58 30 94 '
       '63 91, 28 70 41 93 51 80, 29 82 52 92 39 69, 40 81',
}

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
        self.assertEqual(sum(len(rows.split(', ')) for rows in ANDERSEN.values()), 76)
        for n, rows in ANDERSEN.items():
            self.assertEqual(cycles(n), [tuple(map(int, row.split())) for row in rows.split(', ')])

    def test_a_short_cycle_has_no_tri_mensions(self):
        with self.assertRaises(ValueError):
            tri_mensions((8, 17))


class DottedPolygon(unittest.TestCase):
    def test_the_side_and_place_give_the_next_point(self):
        for n in range(2, 81):
            for c in cycles(n):
                self.assertEqual([next_point(n, p) for p in c], list(c[1:] + c[:1]))

    def test_the_place_names_the_side_to_go_to(self):
        for n in range(2, 40):
            for c in cycles(n):
                for p in c:
                    gap, step = divmod(p, n)
                    if step > gap:
                        self.assertEqual(divmod(next_point(n, p), n), (step, step - gap))

    def test_the_place_among_moving_points_is_the_remainder(self):
        for n in range(2, 40):
            for rs, c in zip(remainder_cycles(n), cycles(n)):
                self.assertEqual([p - p // n for p in c], list(rs))

    def test_a_series_is_the_cycles_first_met_on_one_side(self):
        for n in range(2, 81):
            found = series(n)
            self.assertEqual(sorted(c for s in found for c in s), sorted(cycles(n)))
            for k, s in enumerate(found):
                self.assertEqual({min(c) // n for c in s}, {k})
                self.assertEqual(len(s), max(n - 2 - 3 * k, 1))

    def test_the_series_are_the_rings_of_the_flat_triangle(self):
        for n in range(2, 40):
            for k, s in enumerate(series(n)):
                for c in s:
                    self.assertEqual({min(place(n, p)) for p in c if side(n, p) == 0}, {3 * k - (n - 2)})

    def test_andersens_three_series(self):
        # As he wrote them, with i for n: his first three digits of pattern j
        his = [lambda i, j: (j, (i + 1) * j, i * j - 1),
               lambda i, j: (i + j + 2, (i + 1) * (j + 2) - 1, i * (j + 1) - 2),
               lambda i, j: (2 * i + j + 4, (i + 1) * (j + 4) - 2, i * (j + 2) - 3)]
        for n in range(3, 40):
            for k, digits in enumerate(his[:len(series(n))]):
                full = [c[:3] for c in series(n)[k] if len(c) == 6]
                self.assertEqual(full, [digits(n, j) for j in range(1, n - 1 - 3 * k)])

    def test_still_points_do_not_move(self):
        with self.assertRaises(ValueError):
            next_point(4, 8)


class Matrix(unittest.TestCase):
    def test_every_pair_of_sides_is_one_point(self):
        for n in range(2, 60):
            self.assertEqual({move(n, p) for p in range(1, n * n + 1)},
                             {(a, b) for a in range(1, n + 1) for b in range(1, n + 1)})
            self.assertTrue(all(at(n, *move(n, p)) == p for p in range(1, n * n + 1)))

    def test_the_still_points_are_the_diagonal(self):
        for n in range(2, 60):
            self.assertEqual([matrix(n)[k][k] for k in range(n)], informing(n))
        self.assertEqual(matrix(3), [[3, 1, 2], [4, 6, 5], [7, 8, 9]])

    def test_the_next_side_is_this_one_less_the_last(self):
        for n in range(2, 81):
            for c in cycles(n):
                for here, there in zip(c, c[1:] + c[:1]):
                    a, b = move(n, here)
                    self.assertEqual(move(n, there), (b, (b - a) % (n + 1)))

    def test_the_mirror_changes_the_sign_of_both_sides(self):
        for n in range(2, 40):
            for c in cycles(n):
                for p in c:
                    self.assertEqual(move(n, n * n - p), tuple(n + 1 - s for s in move(n, p)))

    def test_a_profile_is_a_sum(self):
        for n in range(3, 40):
            for c in cycles(n):
                if len(c) == 6:
                    first, middle, last = profile(n, c)
                    self.assertEqual((first + last - middle) % (n + 1), 0)
        self.assertEqual([profile(7, c) for c in cycles(7)],
                         [(1, 2, 1), (1, 3, 2), (1, 4, 3), (1, -3, 4), (1, -2, -3), (2, 4, 2), (2, -3, 3)])

    def test_rows_and_columns_swapped_run_the_cycles_backwards(self):
        for n in range(3, 40):
            where = {p: i for i, c in enumerate(cycles(n)) for p in c}
            for c in cycles(n):
                back = [at(n, *move(n, p)[::-1]) for p in reversed(c)]
                self.assertEqual(len({where[p] for p in back}), 1)
                self.assertEqual([next_point(n, p) for p in back], back[1:] + back[:1])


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


class TurningFigure(unittest.TestCase):
    def test_one_step_is_a_60_degree_turn(self):
        for n in range(2, 40):
            for c in cycles(n):
                for here, there in zip(c, c[1:] + c[:1]):
                    self.assertEqual(place(n, there), turn(place(n, here)))

    def test_a_turn_is_sixty_degrees(self):
        spot = (5, -2, -3)
        length = sum(x * x for x in spot)
        self.assertEqual(sum(a * b for a, b in zip(spot, turn(spot))) * 2, length)  # cos 60 = 1/2
        self.assertEqual(sum(x * x for x in turn(spot)), length)

    def test_only_a_short_cycle_sits_at_the_centre(self):
        for n in range(2, 30):
            spots = {p: place(n, p) for c in cycles(n) for p in c}
            self.assertEqual([p for p, s in spots.items() if s == (0, 0, 0)],
                             [p for c in cycles(n) if len(c) == 2 for p in c])
            if n % 3 != 2:
                self.assertEqual(len(set(spots.values())), n * n - n)

    def test_the_two_triangles_are_the_two_kinds_of_tri_mension(self):
        for n in range(3, 30):
            m = divisor(n)
            points = [p for c in cycles(n) for p in c]
            self.assertEqual(sum(side(n, p) for p in points) * 2, len(points))
            for rs, c in zip(remainder_cycles(n), cycles(n)):
                if len(c) == 6:
                    for t, ps in zip(tri_mensions(rs), tri_mensions(c)):
                        self.assertEqual({side(n, p) for p in ps}, {sum(t) // m - 1})

    def test_still_points_have_no_place(self):
        with self.assertRaises(ValueError):
            place(7, 14)

    def test_n_3_is_two_tetrahedra_seen_corner_on(self):
        # A term is the midpoint of an edge; look along the axis from Form to Emptiness
        corners = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
        front = CORNERS.index(FORM)
        corners[0], corners[front] = corners[front], corners[0]
        middle = {u: tuple(sum(corners[c][i] for c in edge(u)) // 2 for i in range(3)) for u in CYCLE}
        axis = corners[front]
        flat = {u: tuple(3 * x - a * sum(p * q for p, q in zip(m, axis)) for x, a in zip(m, axis))
                for u, m in middle.items()}
        for u in CYCLE:
            for v in CYCLE:
                self.assertEqual(sum(a * b for a, b in zip(flat[u], flat[v])),
                                 sum(a * b for a, b in zip(place(3, u), place(3, v))))

    def test_stars(self):
        self.assertEqual([len(star(n)) for n in range(1, 9)], [6 * (n * n - n) + 1 for n in range(1, 9)])
        dots = star(7)
        self.assertEqual(len(dots), 253)
        self.assertEqual({turn(d) for d in dots}, dots)
        self.assertEqual(sum(max(map(abs, d)) <= 6 for d in dots), 127)


class FortyNine(unittest.TestCase):
    def test_7_and_42(self):
        self.assertEqual((divisor(3), divisor(divisor(3))), (7, 43))
        self.assertEqual(informing(7), [7, 14, 21, 28, 35, 42, 49])
        self.assertEqual([len(c) for c in cycles(7)], [6] * 7)
        self.assertEqual(len({t for c in cycles(7) for t in tri_mensions(c)}), 14)
        self.assertEqual(len({d for c in cycles(7) for d in di_mensions(c)}), 21)


if __name__ == '__main__':
    unittest.main()
