"""python -m unittest torch_nnn.test_system9_terms"""

import unittest
from collections import Counter
from pathlib import Path

from .algebra import kind
from .faces import CODES, below, define, held
from .flips import flips, terms
from .interfaces import NAMES, centres, matula
from .system8_terms import TERMS_8
from .system9_page import pages
from .system9_terms import ENTRIES, TERMS_9

DOCS = Path(__file__).resolve().parent.parent / 'docs'


class TestSystem9(unittest.TestCase):
    def test_every_nesting_of_nine_once(self):
        self.assertEqual(sorted(matula(e.term) for e in ENTRIES), sorted(terms(9)))
        self.assertEqual((len(ENTRIES), len(TERMS_9)), (719, 719))
        self.assertEqual(Counter(kind(matula(e.term)) for e in ENTRIES), {'closed': 286, 'open': 286, 'bridge': 147})
        self.assertEqual(Counter(e.where for e in ENTRIES), {1: 286, 2: 141, 3: 246, 4: 43, 5: 1, 6: 2})

    def test_the_code_is_the_system_8_term_left_without_form(self):
        for e in ENTRIES:
            self.assertEqual(sorted(c.n for c in centres(e.term)), list(range(1, 10)))
            self.assertEqual({n: f - {9} for n, f in held(e.term).items() if n != 9}, held(TERMS_8[e.before].term), e.code)
            self.assertEqual(e.code, f'9{e.before[1:]}-{e.where}')

    def test_only_the_last_two_places_part_form_from_routines_inside_a_branch(self):
        for e in ENTRIES:
            faces = held(e.term)
            inside = any(9 in f for n, f in faces.items() if n != 9)
            together = any({8, 9} <= f for f in faces.values())
            self.assertEqual(inside and not together, e.where in (5, 6), e.code)

    def test_system_8_terms_on_the_faces_tell_them_apart(self):
        faces = [below(matula(e.term)) for e in ENTRIES]
        self.assertEqual({sum(k for _, k in f) for f in faces}, {9})
        self.assertEqual(len({frozenset(m for m, _ in f) for f in faces}), 719)
        self.assertTrue(all(CODES[m] in TERMS_8 for f in faces for m, _ in f))

    def test_flips_stay_in_system_9(self):
        self.assertTrue(all(CODES[m] in TERMS_9 for e in ENTRIES for m in flips(matula(e.term)).values()))

    def test_definitions(self):
        self.assertEqual(len({define(e.term) for e in ENTRIES}), 719)
        self.assertIn('Routines holds the octaexon it makes with', define(TERMS_9['9T9-1-1-1-1-1'].term))

    def test_the_new_centre_pushes_the_others_down(self):
        self.assertEqual(NAMES[9], {1: NAMES[8][1], 2: 'Creative Knowledge', **{n + 1: NAMES[8][n] for n in range(2, 9)}})

    def test_pages_are_current(self):
        found = pages()
        self.assertEqual({p.name for p in (DOCS / 'system9').iterdir()}, {f'T{k}.md' for k in range(1, 10)})
        self.assertEqual(sum(text.count('\n| **9T') for text in found.values()), 2 * 719)      # once in a table, once defined
        for name, text in found.items():
            self.assertEqual(text, (DOCS / name).read_text(encoding='utf-8'), name)


if __name__ == '__main__':
    unittest.main()
