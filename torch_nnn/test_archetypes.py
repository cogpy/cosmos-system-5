"""python -m unittest torch_nnn.test_archetypes"""

import unittest
from collections import Counter
from pathlib import Path

from .archetypes import WORDS, head, name, patterns, steps
from .archetypes_page import pages
from .flips import terms
from .interfaces import matula
from .system9_terms import ENTRIES
from .world_axis import branches, hold

NINE = {e.code: matula(e.term) for e in ENTRIES}


def rubbed(m: int) -> set:
    """The terms left when one centre is rubbed out and what it held moves out."""
    held, out = branches(m), set()
    for i, inside in enumerate(held):
        rest = held[:i] + held[i + 1:]
        out.add(hold(*rest, *branches(inside)))
        out |= {hold(*rest, smaller) for smaller in rubbed(inside)}
    return out


class TestNames(unittest.TestCase):
    def test_known_ones(self):
        self.assertEqual({code: name(NINE[code]) for code in KNOWN}, KNOWN)

    def test_no_two_terms_of_a_system_share_a_name(self):
        for n in range(1, 11):
            found = Counter(map(name, terms(n)))
            self.assertEqual([x for x, times in found.items() if times > 1], [], n)

    def test_a_name_tells_the_system_apart_too(self):
        found = Counter(name(m) for n in range(1, 11) for m in terms(n))
        self.assertEqual(max(found.values()), 1)

    def test_every_word_is_explained(self):
        said = {w.strip(',') for n in range(1, 11) for m in terms(n) for w in name(m).split()}
        known = {w for word in WORDS for w in word.said.split()}
        self.assertEqual(said - known, set())


class TestLayers(unittest.TestCase):
    def test_how_many_in_each(self):
        self.assertEqual(Counter(steps(m)[0] for m in NINE.values()), {0: 433, 1: 171, 2: 67, 3: 28, 4: 11, 5: 5, 6: 2, 7: 1, 9: 1})

    def test_each_layer_is_the_particular_terms_of_a_smaller_system(self):
        for k in range(1, 9):
            inside = {steps(m)[1] for m in NINE.values() if steps(m)[0] == k}
            self.assertEqual(inside, {m for m in terms(9 - k) if steps(m)[0] == 0}, k)

    def test_a_seed_is_a_centre_beside_a_smaller_system(self):
        particular = [m for m in NINE.values() if steps(m)[0] == 0]
        with_seed = {m for m in particular if 'Seed' in name(m)}
        self.assertEqual(with_seed, {hold(*branches(m), 1) for m in terms(8)})
        self.assertEqual((len(with_seed), len(particular) - len(with_seed)), (286, 147))

    def test_a_universal_term_is_named_after_what_is_inside(self):
        for m in NINE.values():
            k, inside = steps(m)
            if k and inside > 1:
                self.assertTrue(name(m).startswith(name(inside) + ', on a Mountain'))


class TestHeads(unittest.TestCase):
    def test_a_head_is_in_a_higher_layer(self):
        for code, m in NINE.items():
            if head(code):
                self.assertGreater(steps(NINE[head(code)])[0], steps(m)[0], code)

    def test_it_ends_at_the_nine_families(self):
        self.assertEqual(sorted(c for c in NINE if head(c) is None), [f'9T{k}-1-1-1-1-1' for k in range(1, 10)])
        self.assertEqual(sorted(steps(NINE[c])[0] for c in NINE if head(c) is None), [5, 5, 5, 5, 5, 6, 6, 7, 9])

    def test_every_particular_term_has_a_head(self):
        under = patterns()
        self.assertEqual(len(under), 268)
        self.assertEqual(sorted(c for found in under.values() for c in found), sorted(c for c in NINE if steps(NINE[c])[0] == 0))
        for code, found in under.items():           # a term and its head have the same System 8 term
            self.assertTrue(all(c.rsplit('-', 1)[0] == code.rsplit('-', 1)[0] for c in found if c[-1] != '1'))


class TestOneFace(unittest.TestCase):
    def test_equal_ladders_are_the_terms_with_one_kind_of_face(self):
        for n in range(3, 11):
            equal = {hold(*[rung(n // k)] * k) for k in range(1, n + 1) if n % k == 0}
            self.assertEqual({m for m in terms(n) if len(rubbed(m)) == 1}, equal, n)
        self.assertEqual([name(NINE[c]) for c in ('9T9-1-1-1-1-1', '9T5-2-2-3-2-2', '9T1-3-3-3-3-3')],
                         ['Ladder of Nine', 'Three Ladders of Three', 'Nine Seeds'])


def rung(n: int) -> int:
    """What the outermost of n nested centres holds."""
    return 1 if n == 1 else hold(rung(n - 1))


class TestPages(unittest.TestCase):
    def test_pages_are_current(self):
        docs = Path(__file__).resolve().parent.parent / 'docs'
        for path, text in pages().items():
            self.assertEqual(text, (docs / path).read_text(encoding='utf-8'), path)


KNOWN = {
    '9T9-1-1-1-1-1': 'Ladder of Nine',
    '9T1-3-3-3-3-3': 'Nine Seeds',
    '9T4-2-4-3-2-4': 'Three Crescents',
    '9T1-1-3-2-4-4': 'Cross and a Trident',
    '9T3-3-2-2-3-2': 'Ladder of Three and Three Pillars',
    '9T9-1-1-1-1-3': 'Ladder of Eight and a Seed',
    '9T3-1-3-3-2-5': 'Crescent Bearing Two Pillars, Beside Two Pillars',
    '9T3-1-1-1-1-3': 'Thrice-Raised Crescent Bearing Two Pillars, Beside a Seed',
    '9T3-3-2-1-1-1': 'Three Pillars, on a Mountain of Three Steps',
    '9T1-3-3-3-3-1': 'Eight Seeds, on a Mountain',
}


if __name__ == '__main__':
    unittest.main()
