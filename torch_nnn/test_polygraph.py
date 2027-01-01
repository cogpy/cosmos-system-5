"""python -m unittest torch_nnn.test_polygraph"""

import json
import re
import unittest
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from .algebra import free_trees, kind, trees
from .flips import flips, terms
from .interfaces import matula, parse
from .matula import nth_prime, prime_index
from .polygraph import (
    FIRST, LAST, balanced, called, down, filled, find, gamma, grow, grow_partition, histories, inside, lowest, made_of, orbits, partition, partitions,
    place, projected, shape, share, size, sort_of, spaces, weight,
)
from .polygraph_page import data, facts, pages
from .system6_terms import ENTRIES as SYSTEM_6
from .system7_terms import ENTRIES as SYSTEM_7
from .system8_terms import ENTRIES as SYSTEM_8
from .system9_terms import ENTRIES as SYSTEM_9
from .system10_terms import ENTRIES as SYSTEM_10
from .term_names import full_name

DOCS = Path(__file__).resolve().parent.parent / 'docs'
SYSTEMS = range(1, LAST + 1)


class TestPoints(unittest.TestCase):

    def test_the_three_sequences(self):
        self.assertEqual([len(partitions(n)) for n in SYSTEMS], [1, 2, 3, 5, 7, 11, 15, 22, 30, 42])
        self.assertEqual([len(terms(n)) for n in SYSTEMS], trees(LAST + 1)[2:])
        self.assertEqual([len(orbits(n)) for n in SYSTEMS], free_trees(LAST + 1)[2:])

    def test_every_term_is_under_one_partition_and_in_one_orbit(self):
        for n in SYSTEMS:
            everything = sorted(terms(n))
            self.assertEqual(sorted(m for _, held in partitions(n) for m in held), everything)
            self.assertEqual(sorted(m for o in orbits(n) for m in o.members), everything)
            for p, held in partitions(n):
                self.assertEqual(sum(p), n)
                self.assertEqual([lowest(m) for m in held], sorted(lowest(m) for m in held))

    def test_campbells_first_terms(self):
        self.assertEqual({matula(parse(text)): name for text, name in FIRST.values()}.keys(), {*terms(1), *terms(2), *terms(3)})
        self.assertEqual([called(m).name for m in sorted(terms(3))], ['Discretion', 'Means', 'Goal', 'Consequence'])


class TestGrowing(unittest.TestCase):

    def test_the_weight_is_what_growing_gives(self):
        here = {1: Fraction(1)}
        for n in SYSTEMS:
            after = defaultdict(Fraction)
            for m, w in here.items():
                self.assertEqual(sum(grow(m).values()), n)
                for x, ways in grow(m).items():
                    after[x] += w * ways / n
            here = after
            self.assertEqual(here, {m: weight(m) for m in terms(n)})
            self.assertEqual(sum(here.values()), 1)

    def test_different_spaces_make_different_terms(self):
        """And so the ways to grow are T / (1 - T), the rooted trees with one node marked."""
        for n in range(1, LAST):
            for m in terms(n):
                self.assertEqual(len(grow(m)), spaces(m))
        t, marked = trees(LAST), [0] * (LAST + 1)
        for n in range(1, LAST + 1):
            marked[n] = t[n] + sum(t[k] * marked[n - k] for k in range(1, n))
        self.assertEqual([sum(len(grow(m)) for m in terms(n)) for n in range(1, LAST)], marked[2:])

    def test_partitions_grow_by_themselves(self):
        for n in range(1, LAST):
            self.assertEqual(projected(n, partition), {p: grow_partition(p) for p, _ in partitions(n)})
        for n in SYSTEMS:
            self.assertEqual({p: sum(map(weight, held)) for p, held in partitions(n)}, {p: share(p) for p, _ in partitions(n)})

    def test_orbits_grow_by_themselves(self):
        for n in range(1, LAST):
            self.assertEqual(len(projected(n, lowest)), len(orbits(n)))

    def test_bridges_grow_up_by_one_kind_at_most(self):
        """Each stays in its kind, goes to the next, or opens. Closed terms never turn into a bridge."""
        seen = {(sort_of(p), sort_of(q)) for n in range(1, LAST) for p, _ in partitions(n) for q in grow_partition(p)}
        self.assertEqual(seen, {
            ('open', 'closed'), ('open', 'open'), ('open', '2-bridge'), ('closed', 'closed'), ('closed', 'open'),
            *((f'{k}-bridge', to) for k in (2, 3, 4) for to in ('open', f'{k}-bridge', f'{k + 1}-bridge'))})
        self.assertEqual([p for p, _ in partitions(1)], [(1,)])

    def test_a_new_kind_of_bridge_in_every_second_system(self):
        for n in SYSTEMS:
            kinds = {sort_of(p) for p, _ in partitions(n)} - {'closed', 'open'}
            self.assertEqual(kinds, {f'{k}-bridge' for k in range(2, n // 2 + 1)})
            for p, held in partitions(n):
                self.assertEqual({kind(m) for m in held}, {'bridge' if sort_of(p).endswith('bridge') else sort_of(p)})
        for k in range(2, 6):
            self.assertEqual([p for p, _ in partitions(2 * k) if sort_of(p) == f'{k}-bridge'], [(k, k)])
            self.assertEqual(share((k, k)), Fraction(1, 2 * k * k))

    def test_new_places_for_form_come_with_new_kinds_of_bridge(self):
        first = {}
        for n, entries in ((6, SYSTEM_6), (7, SYSTEM_7), (8, SYSTEM_8), (9, SYSTEM_9), (10, SYSTEM_10)):
            used = defaultdict(set)
            for e in entries:
                used[int(e.code.split('-')[-1])].add(partition(matula(e.term)))
            for where, found in used.items():
                first.setdefault(where, (n, found))
        self.assertEqual({w: f for w, f in first.items() if w > 3}, {
            4: (6, {(3, 3)}), 5: (8, {(4, 4), (2, 2, 2, 2)}), 6: (8, {(4, 4)}), 7: (10, {(5, 5)})})

    def test_not_everything_does(self):
        with self.assertRaises(ValueError):
            projected(4, kind)

    def test_any_history_turns_into_any_other_by_swaps(self):
        """A history is the circle each new one is put in. Two steps in a row can change places unless the second goes into the first."""
        def number(h):
            held = defaultdict(list)
            for child, parent in enumerate(h, 1):
                held[parent].append(child)

            def m(k):
                out = 1
                for c in held[k]:
                    out *= nth_prime(m(c))
                return out
            return m(0)

        def swapped(h, i):
            a, b = i + 1, i + 2
            turn = {a: b, b: a}
            new = list(h)
            new[i], new[i + 1] = h[i + 1], h[i]
            return tuple(turn.get(p, p) for p in new)
        level = [()]
        for n in range(1, 7):
            level = [(*h, p) for h in level for p in range(n)]
            of = defaultdict(set)
            for h in level:
                of[number(h)].add(h)
            self.assertEqual({m: len(hs) for m, hs in of.items()}, {m: histories(m) for m in terms(n)})
            for hs in of.values():
                seen = [next(iter(hs))]
                left = hs - set(seen)
                for h in seen:
                    for i in range(n - 1):
                        if h[i + 1] != i + 1 and swapped(h, i) in left:
                            left.remove(swapped(h, i))
                            seen.append(swapped(h, i))
                self.assertFalse(left)


class TestFlippingAndFilling(unittest.TestCase):

    def test_the_odds_of_a_flip_are_in_the_partition(self):
        for n in SYSTEMS:
            for m in terms(n):
                for p, x in flips(m).items():
                    k = size(prime_index(p))
                    self.assertIn(k, partition(m))
                    self.assertEqual(Fraction(gamma(m), gamma(x)), Fraction(k, n + 1 - k))

    def test_each_circle_is_filled_on_its_own(self):
        for n in SYSTEMS:
            for m in terms(n):
                self.assertEqual(filled(m), weight(m))

    def test_one_lowest_number(self):
        for n in SYSTEMS:
            for o in orbits(n):
                self.assertEqual([m for m in o.members if all(x >= m for x in flips(m).values())], [o.lowest])
                self.assertTrue(all(down(m)[-1] == o.lowest for m in o.members))
                self.assertIn(sum(map(balanced, o.members)), (1, 2))


class TestWords(unittest.TestCase):

    def test_shapes(self):
        self.assertEqual([shape(m) for m in (11, 16, 12, 529)], ['chain of 5', 'star of 4', 'spider with legs 2, 1, 1', 'lobster'])
        self.assertEqual(shape(70), 'caterpillar with leaves 2, 1, 0, 1')
        # There are 2^(k-4) + 2^(k//2 - 2) caterpillars with k nodes, counting chains, stars and some spiders.
        named = Counter(o.shape.split()[0] for o in orbits(10))
        thin = sum(1 for o in orbits(10) if o.shape.startswith('spider') and sorted(map(int, re.findall(r'\d+', o.shape)))[-3] == 1)
        self.assertEqual(named['caterpillar'] + named['double'] + named['chain'] + named['star'] + thin, 2 ** 7 + 2 ** 3)
        for n in SYSTEMS:
            for o in orbits(n):
                self.assertEqual({shape(m) for m in o.members}, {o.shape})

    def test_what_a_term_is_made_of(self):
        self.assertEqual(made_of(called(13).term), 'Knowledge(2) holds S3-2, Means.')
        self.assertEqual(made_of(called(529).term), 'Role Knowledge(5) and Conceptual Knowledge(6) each hold T3, Idea Transference.')
        self.assertEqual(place(13), 'In orbit 12, a spider with legs 2, 1, 1, one flip from its lowest term, T2. 3 of 24 histories lead to it.')
        self.assertEqual(place(6), 'In orbit 5, a chain of 4, one flip from its lowest term, S3-1. One of its flips gives the same term back. '
                                   '3 of 6 histories lead to it.')

    def test_finding(self):
        self.assertTrue(next(find('5+5')).startswith('5 + 5, 5-bridge: 45 terms in 45 orbits'))
        self.assertEqual(list(find('T8')), list(find('13')))
        self.assertIn('  flips to  T2                       12  odds 4 : 1', list(find('T8')))


class TestNames(unittest.TestCase):

    def test_no_two_terms_of_a_system_share_a_name(self):
        for entries in (SYSTEM_6, SYSTEM_7, SYSTEM_8, SYSTEM_9, SYSTEM_10):
            named = {called(matula(e.term)).name for e in entries}
            self.assertEqual(len(named), len(entries))

    def test_steps_of_one_kind_are_said_once(self):
        said = {code: full_name(code, 'X', called(m).term)[3:] for n in (6, 10) for m in terms(n) for code in [called(m).code]}
        for code, words in {
                '6T9-1-1': 'Held in Routines and the Body', '6T3-3-3': 'Facing Routines and Form', '6T4-2-2': 'Drawing on Routines Round Form',
                '6T4-2-4': 'Drawing on Routines and Form', '6T9-1-3': 'Held in Routines, Answered by Form',
                '10T9-1-1-1-1-1-1': 'Held from a Role to the Body', '10T1-3-3-3-3-3-3': 'Facing All from a Role to Form',
                '10T7-1-1-1-1-3-2': 'Held from a Role to Emotion, Facing Routines Round Form',
                '10T8-3-2-4-3-3-2': 'Facing a Role Round Thought and the Senses, and Emotion, and Routines Round Form'}.items():
            self.assertEqual(said[code], words)


class TestPages(unittest.TestCase):

    def test_pages_are_current(self):
        for name, text in pages().items():
            self.assertTrue((DOCS / name).read_text(encoding='utf-8') == text, name)

    def test_data_is_current(self):
        text = data()
        self.assertTrue((DOCS / 'polygraph' / 'data.js').read_text(encoding='utf-8') == text)
        rows = [json.loads(line.rstrip(',')) for line in text.splitlines() if line.startswith('[') and len(line) > 1]
        self.assertEqual(Counter(len(r) for r in rows), {3: 138, 4: 435, 8: 3046})

    def test_what_the_drawn_page_says(self):
        page, known = (DOCS / 'polygraph' / 'index.html').read_text(encoding='utf-8'), facts()
        self.assertIn(f"in all {known['ORBITS']} orbits exactly one term", page)
        self.assertIn(f"Of the {known['TEN']} terms of System 10, {known['ALONE']} are the only one with their partition in their orbit", page)
        self.assertEqual(known['MOST'], 5)
        for k in range(2, 6):
            self.assertIn(f'{k}-bridges {"begin " if k == 2 else ""}at {k}+{k} in System {2 * k}', page)
            self.assertIn(f'--b{k}:', page)
        self.assertEqual(inside(529), [9, 9])
        self.assertEqual(called(9).code, 'T3')


if __name__ == '__main__':
    unittest.main()
