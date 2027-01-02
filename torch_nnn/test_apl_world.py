"""python -m unittest torch_nnn.test_apl_world"""

import random
import re
import sys
import unittest
from collections import Counter
from math import prod
from pathlib import Path

from .algebra import kind
from .apl import GROUPS, LARGER, holders, nest, shapes, term
from .apl_world import LINKED, ORDERS, PATTERNS, best, both_ways, by_orbit, chance, choice, gather, left, nearest, nestings, nine, reach, seats, settled, shuffled, swapped, together
from .apl_world_page import CHANCE, ORDER_CHANCE, pages
from .flips import terms
from .interfaces import matula
from .polygraph import lowest, orbits

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))


class TestNine(unittest.TestCase):
    def test_every_pattern_has_eight_others_joined_to_it_by_links(self):
        for p in PATTERNS:
            held = set(nine(p))
            self.assertEqual((len(held), p in held), (9, True), p)
            joined = {p}
            for _ in held:
                joined |= {q for r in joined for q in LINKED[r] if q in held}
            self.assertEqual(joined, held, p)

    def test_direct_links_come_first_and_then_the_nearest_number(self):
        for p in PATTERNS:
            others = set(nine(p)) - {p}
            direct = sorted(LINKED[p], key=lambda q: (abs(q - p), q))
            self.assertLessEqual(set(direct[:8]), others, p)


class TestNestings(unittest.TestCase):
    def test_the_same_as_trying_every_choice(self):
        tried = 0
        for p in PATTERNS:
            if prod(max(1, len(h)) for h in holders(nine(p)).values()) <= 60:
                self.assertEqual(set(nestings(nine(p))), shapes(nine(p)), p)
                tried += 1
        self.assertGreater(tried, 60)

    def test_the_nearest_moves_nothing(self):
        for p in PATTERNS:
            self.assertEqual(nearest(p), matula(term(nine(p))))
            self.assertEqual(nestings(nine(p))[nearest(p)], 0)

    def test_a_choice_makes_its_term_with_that_many_moves(self):
        for p, m in seats().items():
            made = choice(nine(p), m)
            held = holders(nine(p))
            self.assertEqual(matula(nest(made)), m)
            self.assertTrue(all(q in held[k] if held[k] else q == 0 for k, q in made.items()), p)
            self.assertEqual(sum(q != max(held[k]) for k, q in made.items() if held[k]), nestings(nine(p))[m])


class TestSeats(unittest.TestCase):
    def test_everyone_has_one_of_their_own_and_466_are_left(self):
        self.assertEqual(set(seats()), set(PATTERNS))
        self.assertEqual(len(set(seats().values())), 253)
        self.assertEqual(len(left()), 466)
        self.assertEqual(Counter([*seats().values(), *left()]), Counter(terms(9)))

    def test_no_other_seating_moves_fewer(self):
        """Prices that no seat undercuts and that add up to the moves made."""
        cost = {p: nestings(nine(p)) for p in PATTERNS}
        found, row, column = best(cost)
        for p, options in cost.items():
            for m, moves in options.items():
                self.assertLessEqual(row[p] + column.get(m, 0), moves)
        self.assertLessEqual(max(column.values(), default=0), 0)
        self.assertEqual(sum(row.values()) + sum(column.values()), sum(cost[p][m] for p, m in found.items()))
        self.assertEqual(found, seats())

    def test_what_every_best_seating_shares(self):
        always, never = settled()
        self.assertLessEqual(always, set(seats().values()))
        self.assertLessEqual(never, set(left()))
        cost = {p: nestings(nine(p)) for p in PATTERNS}
        least = sum(cost[p][m] for p, m in seats().items())
        for m in sorted(seats().values())[::9]:
            without = best({p: {x: c for x, c in options.items() if x != m} for p, options in cost.items()})[0]
            again = without and sum(cost[p][x] for p, x in without.items())
            self.assertEqual(again != least, m in always, m)
        for m in left()[::12]:
            # a seat is worth a half more than it costs, so it is taken if that moves no one else
            keen = best({p: {x: 2 * c - (x == m) for x, c in options.items()} for p, options in cost.items()})[0]
            self.assertEqual(m not in keen.values(), m in never, m)

    def test_matching_by_hand(self):
        self.assertEqual(best({1: {7: 0, 8: 2}, 2: {7: 0, 9: 1}})[0], {1: 7, 2: 9})
        self.assertIsNone(best({1: {7: 0}, 2: {7: 0}})[0])


class TestCity(unittest.TestCase):
    """The same in System 8, where there are 286 terms in 47 orbits for 253 patterns in 36 sequences."""
    def test_the_sums(self):
        self.assertEqual((sum(len(g.patterns) for g in GROUPS), len(GROUPS)), (253, 36))
        self.assertEqual((sum(len(x.members) for x in orbits(8)), len(orbits(8))), (286, 47))

    def test_no_36_orbits_have_room(self):
        sizes = sorted((len(x.members) for x in orbits(8)), reverse=True)
        self.assertEqual(sum(sizes[:36]), 245)
        self.assertGreater(max(len(g.patterns) for g in GROUPS), sizes[0])

    def test_four_are_left_standing(self):
        city = reach(LARGER, many=8)
        self.assertEqual((city.plain, city.any_way, city.seated, city.moved), (113, 280, 249, 199))
        self.assertEqual(city.closed + city.open + city.bridge, 253)

    def test_how_the_patterns_lie_in_the_orbits(self):
        found = by_orbit(LARGER, 8)
        self.assertEqual((len(found), max(found.values()), sum(found.values())), (37, 28, 253))

    def test_sequences_are_not_orbits(self):
        orbit = {p: lowest(matula(term(gather(p, LINKED, many=8)))) for p in PATTERNS}
        self.assertEqual(together(orbit, [g.patterns for g in GROUPS]), 40)
        self.assertEqual(together({1: 'a', 2: 'a', 3: 'b', 4: 'a'}, [(1, 2), (3, 4)]), 1)


class TestChance(unittest.TestCase):
    def test_a_strict_shuffle_keeps_how_many(self):
        made = swapped(random.Random(1))
        self.assertEqual({p: len(q) for p, q in made.items()}, {p: len(q) for p, q in LARGER.items()})
        self.assertEqual({p: len(q) for p, q in both_ways(made).items()}, {p: len(q) for p, q in LINKED.items()})
        self.assertLess(sum(set(made[p]) == set(LARGER[p]) for p in PATTERNS), 60)
        self.assertTrue(all(q < p for p, above in made.items() for q in above))

    def test_a_loose_shuffle_keeps_how_many_larger(self):
        made = shuffled(random.Random(1))
        self.assertEqual({p: len(q) for p, q in made.items()}, {p: len(q) for p, q in LARGER.items()})

    def test_the_real_links_are_measured_the_same_way(self):
        self.assertEqual(reach(LARGER), (165, 92, 133, 28, 702, 253, 89))


class TestLinks(unittest.TestCase):
    def test_both_ways(self):
        self.assertEqual(sum(map(len, LINKED.values())), 2 * sum(map(len, LARGER.values())))

    def test_all_the_bridges_can_be_reached(self):
        reached = set().union(*(nestings(nine(p)) for p in PATTERNS))
        self.assertEqual(len(reached), 702)
        self.assertEqual(sum(kind(m) == 'bridge' for m in reached), 147)


class TestPages(unittest.TestCase):
    def test_pages_are_current(self):
        for path, text in pages().items():
            self.assertEqual(text, (ROOT / 'docs' / path).read_text(encoding='utf-8'), path)

    def test_the_shuffles_in_the_table(self):
        for how, said in CHANCE.items():
            for found in chance(6, how):
                for what, (low, _, high) in said.items():
                    self.assertTrue(low <= getattr(found, what) <= high, (how, what))

    def test_the_other_orders_in_the_table(self):
        self.assertEqual(set(ORDER_CHANCE), set(ORDERS))
        for order, most in ORDER_CHANCE.items():
            for found in chance(3, order=order):
                self.assertTrue(found.seated <= most[0] and found.plain <= most[1] and found.closed <= most[2], order)

    def test_picture_is_current(self):
        import apl_world_figure
        drawn = apl_world_figure.figure()
        self.assertEqual(drawn, (ROOT / 'docs' / 'figures' / 'apl-world.svg').read_text(encoding='utf-8'))
        world = [s for s in re.findall('<title>(.*?)</title>', drawn) if s.startswith('9T')]
        self.assertEqual((len(world), sum(s.endswith('no pattern') for s in world)), (719, 466))


if __name__ == '__main__':
    unittest.main()
