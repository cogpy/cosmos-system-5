"""python -m unittest torch_nnn.test_operations"""

import random
import unittest
from math import factorial

from .interfaces import matula, parse
from .matula import enumerate_matula_trees, nth_prime, prime_factorization, prime_index
from .operations import (
    E, LAWS, MEANING, ONE, OPERATIONS, ORDER, X, ZERO, grown, holds, opened, plus, put_in, times,
)


def some_species(rnd, empty=True):
    return (rnd.randint(0, 3) if empty else 0,) + tuple(rnd.randint(0, 4) for _ in range(ORDER - 1))


def children(m):
    return [prime_index(p) for p, e in prime_factorization(m) for _ in range(e)] if m > 1 else []


def places(m):
    """What a term becomes when one centre is added at each place, places alike counted once."""
    out = [2 * m]
    for c in sorted(set(children(m))):
        out += [m // nth_prime(c) * nth_prime(grown_child) for grown_child in places(c)]
    return out


def terms(system):
    return {t.matula for t in enumerate_matula_trees(system + 1)}


class Laws(unittest.TestCase):
    def test_there_is_one_for_every_pair(self):
        self.assertEqual({(c, r) for c in LAWS for r in LAWS[c]}, {(c, r) for c in OPERATIONS for r in OPERATIONS})
        self.assertEqual(set(MEANING), set(OPERATIONS))

    def test_both_sides_count_the_same_for_any_species(self):
        rnd = random.Random(7)
        for _ in range(12):
            f, g, h, k = some_species(rnd), some_species(rnd, False), some_species(rnd, False), some_species(rnd)
            for c in OPERATIONS:
                for r in OPERATIONS:
                    self.assertTrue(holds(c, r, f, g, h, k), (LAWS[c][r].formula, f, g, h, k))

    def test_a_wrong_law_would_be_noticed(self):
        f, g = (1, 2, 0, 1, 3, 0, 1, 2), (0, 1, 1, 0, 2, 1, 0, 1)
        self.assertNotEqual(opened(times(f, g))[:-1], times(opened(f), opened(g))[:-1])
        self.assertNotEqual(put_in(f, g), put_in(g, (0,) + f[1:]))

    def test_nothing_can_be_put_in_that_is_there_on_no_points(self):
        with self.assertRaises(ValueError):
            put_in(E, E)


class TheEquation(unittest.TestCase):
    def test_a_collection_is_what_is_left_when_one_is_taken_away(self):
        self.assertEqual(opened(E)[:-1], E[:-1])
        self.assertEqual(plus(ONE, tuple([0] + [1] * (ORDER - 1))), E)

    def test_it_gives_rooted_trees(self):
        t = grown(E)
        self.assertEqual(t, tuple(n ** (n - 1) if n else 0 for n in range(ORDER)))      # Cayley
        self.assertEqual(t, times(X, put_in(E, t)))

    def test_campbells_terms_are_its_solutions(self):
        # On labelled points each term counts once for every labelling that looks different
        def symmetries(m):
            kids, out = children(m), 1
            for c in set(kids):
                out *= symmetries(c) ** kids.count(c) * factorial(kids.count(c))
            return out
        for system in range(1, ORDER - 1):
            self.assertEqual(sum(factorial(system + 1) // symmetries(m) for m in terms(system)), grown(E)[system + 1])


class OnTheTerms(unittest.TestCase):
    def test_a_new_centre_round_a_term_gives_the_closed_terms(self):
        for system in range(2, 7):
            closed = {nth_prime(m) for m in terms(system - 1)}
            self.assertEqual(closed, {m for m in terms(system) if len(children(m)) == 1})

    def test_adding_a_centre_leads_to_every_term_of_the_next_system(self):
        ways = []
        for system in range(1, 7):
            grown_terms = [g for m in terms(system) for g in places(m)]
            ways.append(len(grown_terms))
            self.assertEqual(set(grown_terms), terms(system + 1))
        self.assertEqual(ways, [2, 5, 13, 35, 95, 262])

    def test_without_conjunction_only_the_nested_term_is_left(self):
        for system in range(1, 7):
            def single(m):
                return len(children(m)) <= 1 and all(map(single, children(m)))
            self.assertEqual(len([m for m in terms(system) if single(m)]), 1)
        self.assertTrue(single(matula(parse('((((1)2)3)4)'))))                          # his Term 9

    def test_without_recursion_only_the_term_all_apart_is_left(self):
        for system in range(1, 7):
            self.assertEqual([m for m in terms(system) if not any(children(c) for c in children(m))], [2 ** system])
        self.assertEqual(matula(parse('(1)(2)(3)(4)')), 2 ** 4)                         # his Term 1

    def test_a_rule_with_no_way_to_stop_makes_nothing(self):
        self.assertEqual(grown(X), ZERO)
        self.assertEqual(grown(ONE), X)
        self.assertEqual(grown(plus(ONE, X)), tuple(factorial(n) if n else 0 for n in range(ORDER)))  # one chain


if __name__ == '__main__':
    unittest.main()
