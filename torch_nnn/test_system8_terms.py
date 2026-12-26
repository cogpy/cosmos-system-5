"""python -m unittest torch_nnn.test_system8_terms"""

import unittest
from collections import Counter
from pathlib import Path

from .algebra import kind
from .faces import CODES, below, define, held
from .flips import flips, terms
from .interfaces import NAMES, centres, matula
from .system6_terms import ENTRIES as SYSTEM_6
from .system7_terms import ENTRIES as SYSTEM_7
from .system7_terms import TERMS_7, carry_on, entries
from .system8_page import page
from .system8_terms import ENTRIES, TERMS_8

ROOT = Path(__file__).resolve().parent.parent


class TestRule(unittest.TestCase):
    def test_every_nesting_of_eight_once(self):
        self.assertEqual(sorted(matula(e.term) for e in ENTRIES), sorted(terms(8)))
        self.assertEqual((len(ENTRIES), len(TERMS_8)), (286, 286))
        self.assertEqual(Counter(kind(matula(e.term)) for e in ENTRIES), {'closed': 115, 'open': 115, 'bridge': 56})

    def test_the_two_new_places_change_nothing_in_system_7(self):
        before = [(e.code, e.term) for e in SYSTEM_6]
        self.assertEqual(carry_on(before, elsewhere=True), carry_on(before))

    def test_the_code_is_the_system_7_term_left_without_form(self):
        for e in ENTRIES:
            self.assertEqual(sorted(c.n for c in centres(e.term)), [1, 2, 3, 4, 5, 6, 7, 8])
            self.assertEqual({n: f - {8} for n, f in held(e.term).items() if n != 8}, held(TERMS_7[e.before].term), e.code)
            self.assertEqual(e.code, f'8{e.before[1:]}-{e.where}')

    def test_the_last_number_is_where_form_is(self):
        for e in ENTRIES:
            faces = held(e.term)
            around = [n for n in faces if n != 8 and 8 in faces[n]]
            with_routines = any({7, 8} <= f for f in faces.values())
            if e.where == 1:
                self.assertEqual([c.n for c in e.term], [8])
            elif e.where == 3:
                self.assertEqual(around, [])
            else:
                holder = min(around, key=lambda n: len(faces[n]))
                beside = [n for n in faces[holder] if n not in (holder, 8)]
                self.assertEqual(with_routines, e.where in (2, 4), e.code)
                self.assertEqual(holder == 7, e.where == 2, e.code)
                self.assertEqual(bool(beside), e.where in (4, 6), e.code)
        self.assertEqual(Counter(e.where for e in ENTRIES), {1: 115, 2: 55, 3: 98, 4: 14, 5: 2, 6: 2})

    def test_it_also_reaches_all_of_system_9(self):
        nine = entries(9, carry_on([(e.code, e.term) for e in ENTRIES], elsewhere=True))
        self.assertEqual({matula(e.term) for e in nine}, set(terms(9)))
        self.assertEqual(len({e.code for e in nine}), 719)


class TestTable(unittest.TestCase):
    def test_system_7_terms_on_the_faces_tell_them_apart(self):
        faces = [below(matula(e.term)) for e in ENTRIES]
        self.assertEqual({sum(k for _, k in f) for f in faces}, {8})
        self.assertEqual(len({frozenset(m for m, _ in f) for f in faces}), 286)
        self.assertTrue(all(CODES[m] in TERMS_7 for f in faces for m, _ in f))

    def test_flips_stay_in_system_8(self):
        self.assertTrue(all(CODES[m] in TERMS_8 for e in ENTRIES for m in flips(matula(e.term)).values()))

    def test_definitions(self):
        self.assertEqual(len({define(e.term) for e in ENTRIES}), 286)
        self.assertIn('Routines holds the heptametron it makes with', define(TERMS_8['8T9-1-1-1-1'].term))

    def test_virtual_divides_into_civic_and_role(self):
        self.assertEqual(NAMES[8], {1: NAMES[7][1], 2: 'Civic Knowledge', 3: 'Role Knowledge', **{n + 1: NAMES[7][n] for n in range(3, 8)}})
        self.assertEqual(NAMES[7][2], 'Virtual Knowledge')

    def test_page_is_current(self):
        self.assertEqual(page(), (ROOT / 'docs' / 'SYSTEM8_TERMS.md').read_text(encoding='utf-8'))
        self.assertEqual(len(SYSTEM_7), 115)


if __name__ == '__main__':
    unittest.main()
