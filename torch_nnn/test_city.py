"""python -m unittest torch_nnn.test_city"""

import sys
import unittest
from collections import Counter
from itertools import combinations
from pathlib import Path

from .algebra import kind
from .apl import CATEGORIES
from .city import CITY, WORLD, halves, how_many, new, sizes, twins
from .flips import terms
from .interfaces import matula, parse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))


class TestTwins(unittest.TestCase):
    def test_one(self):
        term = '((1)2)(3)'
        self.assertEqual(twins(matula(parse(term))), (matula(parse('(((1)2)(3)4)')), matula(parse('((1)2)(3)(4)'))))

    def test_the_city_is_in_the_world_twice_and_the_rest_is_new(self):
        found = Counter(t for m in terms(CITY) for t in twins(m)) + Counter(new())
        self.assertEqual(found, Counter(terms(WORLD)))
        self.assertEqual(len(new()), 147)

    def test_the_first_is_closed_and_the_second_open(self):
        for m in terms(CITY):
            self.assertEqual([kind(t) for t in twins(m)], ['closed', 'open'])


class TestHalves(unittest.TestCase):
    def test_every_term_is_in_one_half(self):
        for n in range(3, 11):
            one, other = halves(n)
            self.assertEqual(Counter(one + other), Counter(terms(n)), n)
            self.assertEqual((len(one), len(other)), how_many(n), n)

    def test_only_the_city_has_equal_halves(self):
        self.assertEqual(how_many(CITY), (143, 143))
        # Systems 2 and 3 have no bridges, so theirs are equal as a matter of course
        self.assertEqual([n for n in range(2, 31) if len(set(how_many(n))) == 1], [2, 3, CITY])

    def test_the_first_half_is_larger_before_and_smaller_after(self):
        for n in range(4, 31):
            one, other = how_many(n)
            self.assertEqual((one > other) - (one < other), (n < CITY) - (n > CITY), n)

    def test_the_same_place_in_both_halves_is_the_same_smaller_term(self):
        one, other = halves(CITY)
        for smaller, a, b in zip(terms(CITY - 1), one, other):
            self.assertEqual(twins(smaller), (a, b))


class TestSevens(unittest.TestCase):
    def test_three_times_construction(self):
        self.assertEqual(len(CATEGORIES['Construction']), 7 * 7)
        self.assertEqual(len(new()), 3 * len(CATEGORIES['Construction']))

    def test_only_here(self):
        """How many bridges each System has, and where 49 goes into that."""
        bridges = {n: sum(how_many(n)) - 2 * sum(how_many(n - 1)) for n in range(4, 31)}
        self.assertEqual([n for n, many in bridges.items() if many % 49 == 0], [WORLD])

    def test_sizes_never_make_three_forty_nines(self):
        many = sizes()
        self.assertEqual(sum(many.values()), 147)
        whole = [set(s) for k in range(1, len(many) + 1) for s in combinations(many, k) if sum(many[p] for p in s) == 49]
        self.assertTrue(whole)
        self.assertFalse([1 for a, b in combinations(whole, 2) if not a & b])


class TestFigure(unittest.TestCase):
    def test_it_is_current_and_has_every_term(self):
        import city_figure
        drawn = city_figure.figure()
        self.assertEqual(drawn, (ROOT / 'docs' / 'figures' / 'city-and-world.svg').read_text(encoding='utf-8'))
        self.assertEqual(drawn.count('<title>'), len(terms(CITY)) + len(terms(WORLD)))


if __name__ == '__main__':
    unittest.main()
