import unittest

from .matula import enumerate_matula_trees, nth_prime
from .proliferation import CENTRE, ENNEAGRAM, O, S, X, chart, elaborate, kind, terms, words
from .simplex import TERMS


def matula(t):
    m = 1
    for circle in t:
        m *= nth_prime(matula(circle))
    return m


class TestProliferation(unittest.TestCase):
    rows = {row['system']: row for row in chart(10)}

    def test_terms_are_the_rooted_trees(self):
        for n in range(1, 7):
            self.assertEqual({matula(t) for t in terms(n)}, {t.matula for t in enumerate_matula_trees(n + 1)})

    def test_nine_moves_on_one_centre_are_system_4(self):
        self.assertEqual(len(ENNEAGRAM), 9)
        self.assertEqual({matula(move(CENTRE)) for move in ENNEAGRAM.values()}, set(TERMS.values()))
        self.assertEqual(self.rows[4]['left'], frozenset())

    def test_x_is_the_one_move_that_is_not_a_word(self):
        self.assertEqual(matula(X(CENTRE)), TERMS[3])
        self.assertNotIn(X(CENTRE), elaborate(words(3), frozenset({CENTRE})))

    def test_enneagrams_never_overlap(self):
        for n, row in self.rows.items():
            self.assertEqual(len(row['reached']), row['expected'], n)
            self.assertLessEqual(row['reached'], terms(n), n)

    def test_pattern_repeats_every_third_system(self):
        for n in range(4, 8):
            self.assertEqual(self.rows[n + 3]['expected'], 9 * self.rows[n]['expected'])

    def test_left_over(self):
        self.assertEqual({n: len(r['left']) for n, r in self.rows.items()},
                         {4: 0, 5: 2, 6: 12, 7: 34, 8: 124, 9: 395, 10: 1113})
        self.assertEqual({matula(t) for t in self.rows[5]['left']}, {15, 21})
        self.assertEqual({kind(t) for t in self.rows[5]['left']}, {'bridge'})

    def test_left_over_grows_by_bridges_only(self):
        """The closed and the open terms left over are O and S of last System's; only bridges are new."""
        for n in range(5, 10):
            before, now = self.rows[n]['left'], self.rows[n + 1]['left']
            self.assertEqual({t for t in now if kind(t) == 'closed'}, {O(t) for t in before}, n)
            self.assertEqual({t for t in now if kind(t) == 'open'}, {S(t) for t in before}, n)

    def test_o_closes_and_s_opens(self):
        for t in terms(5):
            self.assertEqual((kind(O(t)), kind(S(t))), ('closed', 'open'))


if __name__ == '__main__':
    unittest.main()
