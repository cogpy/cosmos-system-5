"""python -m unittest torch_nnn.test_algebra"""

import math
import unittest

from .algebra import (
    TRIADS, UNITS, ZERO_DIVISORS, address, automorphisms, bridges, free_trees, heatmap, j_fraction, kind,
    nested_partitions, self_other_pairs, trees,
)
from .matula import MatulaTree, enumerate_matula_trees, is_prime, nth_prime, prime_index

SHAPES = {n: [t.matula for t in enumerate_matula_trees(n)] for n in range(1, 10)}


def neighbours(m):
    """Adjacency of the tree m, forgetting the root."""
    adj = []

    def add(node, parent):
        me = len(adj)
        adj.append([] if parent is None else [parent])
        for child in node.children:
            adj[me].append(len(adj))
            add(child, me)
    add(MatulaTree.from_matula(m).root, None)
    return adj


def rooted_at(adj, v, parent=None):
    out = 1
    for w in adj[v]:
        if w != parent:
            out *= nth_prime(rooted_at(adj, w, v))
    return out


class AlgebraTest(unittest.TestCase):
    def test_primes_by_number(self):
        primes = [n for n in range(2000) if is_prime(n)]
        self.assertEqual([nth_prime(i) for i in range(1, len(primes) + 1)], primes)
        self.assertEqual([prime_index(p) for p in primes], list(range(1, len(primes) + 1)))
        self.assertEqual((nth_prime(52711), prime_index(648391)), (648391, 52711))     # the chains of nine and ten centres
        for n in (-1, 0, 1, 4, 648390):
            with self.assertRaises(ValueError):
                prime_index(n)

    def test_kinds_are_counted_by_the_series(self):
        t, b = trees(9), bridges(9)
        for n in range(3, 10):
            kinds = [kind(m) for m in SHAPES[n]]
            self.assertEqual([kinds.count(k) for k in ('open', 'closed', 'bridge')], [t[n - 1], t[n - 1], b[n]])
        self.assertEqual(b[5:], [1, 2, 8, 19, 56])

    def test_otter_counts_trees_up_to_moving_the_root(self):
        free = free_trees(9)
        for n in range(1, 10):
            self.assertEqual(free[n], len({min(rooted_at(adj, v) for v in range(n)) for adj in map(neighbours, SHAPES[n])}))

    def test_orbit_stabilizer_from_valuations(self):
        # Trees on n labelled nodes with a fixed root: n^(n-2) (Cayley)
        for n in range(2, 10):
            self.assertEqual(sum(math.factorial(n - 1) // automorphisms(m) for m in SHAPES[n]), n ** (n - 2))

    def test_every_free_tree_is_rooted_open_and_closed_equally_often(self):
        for n in range(3, 10):
            for adj in map(neighbours, SHAPES[n]):
                kinds = [kind(m) for m in {rooted_at(adj, v) for v in range(n)}]
                self.assertEqual(kinds.count('open'), kinds.count('closed'))

    def test_like_pairs_need_an_even_number_of_nodes(self):
        _, same = self_other_pairs(9)
        self.assertEqual([n for n in range(10) if same[n]], [2, 4, 6, 8])

    def test_trees_follow_motzkin_until_system_5(self):
        motzkin = [1, 1, 2, 4, 9, 21, 51, 127, 323, 835]
        self.assertEqual(trees(5)[1:], motzkin[:5])
        self.assertEqual(trees(6)[6], motzkin[5] - 1)
        b, l = j_fraction(motzkin, 5)
        self.assertEqual((set(b), set(l)), ({1}, {1}))
        b, l = j_fraction(trees(10)[1:], 5)
        self.assertEqual((b[:2], l[:2], b[2]), ([1, 1], [1, 1], 0))

    def test_trees_are_partitions_nested_without_limit(self):
        partitions = [1, 1, 2, 3, 5, 7, 11, 15, 22]
        self.assertEqual(nested_partitions(9, 1)[1:], [1] * 9)
        self.assertEqual(nested_partitions(9, 2)[1:], partitions)
        self.assertEqual(nested_partitions(9, 8), trees(9))
        for depth in range(1, 9):
            for n in range(1, 10):
                shallow = [m for m in SHAPES[n] if MatulaTree.from_matula(m).height <= depth]
                self.assertEqual(nested_partitions(9, depth)[n], len(shallow))

    def test_the_kind_of_a_term_shows_in_its_partition(self):
        for n in range(2, 9):
            over = {}
            for m in SHAPES[n + 1]:
                partition = tuple(sorted((c.size for c in MatulaTree.from_matula(m).root.children), reverse=True))
                over.setdefault(partition, []).append(kind(m))
            self.assertEqual({p: len(k) for p, k in over.items()}, heatmap(n))
            for p, kinds in over.items():
                self.assertEqual(set(kinds), {'open' if 1 in p else 'closed' if len(p) == 1 else 'bridge'})

    def test_services_are_zero_divisors_times_units(self):
        self.assertEqual(UNITS, [1, 2, 4, 5, 7, 8])
        self.assertEqual(ZERO_DIVISORS, list(TRIADS))
        self.assertEqual(len({address(z, u) for z in ZERO_DIVISORS for u in UNITS}), 18)
        for u in UNITS:
            here, there = address(3, u), address(3, 9 - u)
            self.assertEqual(here[1], there[1])
            self.assertNotEqual(here[2], there[2])

    def test_the_142857_cycle_turns_steadily_through_the_dimensions(self):
        cycle = [1, 4, 2, 8, 5, 7]
        self.assertEqual([address(3, u)[1] for u in cycle], ['performance', 'commitment', 'potential'] * 2)


if __name__ == '__main__':
    unittest.main()
