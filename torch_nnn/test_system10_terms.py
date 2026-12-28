"""python -m unittest torch_nnn.test_system10_terms"""

import unittest
from collections import Counter
from pathlib import Path

from .algebra import kind
from .faces import CODES, below, define, held
from .flips import flips, terms
from .interfaces import NAMES, ROLES, Words, analyse, centres, groups, matula, write
from .system7_terms import carry_on, title
from .system8_terms import ENTRIES as SYSTEM_8
from .system9_terms import ENTRIES as SYSTEM_9
from .system9_terms import TERMS_9
from .system10_page import pages
from .system10_terms import ENTRIES, TERMS_10, part

DOCS = Path(__file__).resolve().parent.parent / 'docs'
MISSED = '10T3-1-3-2-4-2-7'


class TestRule(unittest.TestCase):
    def test_every_nesting_of_ten_once(self):
        self.assertEqual(sorted(matula(e.term) for e in ENTRIES), sorted(terms(10)))
        self.assertEqual((len(ENTRIES), len(TERMS_10)), (1842, 1842))
        self.assertEqual(Counter(kind(matula(e.term)) for e in ENTRIES), {'closed': 719, 'open': 719, 'bridge': 404})
        self.assertEqual(Counter(e.where for e in ENTRIES), {1: 719, 2: 364, 3: 621, 4: 125, 5: 6, 6: 6, 7: 1})

    def test_the_seventh_place_changes_nothing_before(self):
        self.assertFalse(any(e.where == 7 for e in (*SYSTEM_8, *SYSTEM_9)))

    def test_the_code_is_the_system_9_term_left_without_form(self):
        for e in ENTRIES:
            self.assertEqual(sorted(c.n for c in centres(e.term)), list(range(1, 11)))
            self.assertEqual({n: f - {10} for n, f in held(e.term).items() if n != 10}, held(TERMS_9[e.before].term), e.code)
            self.assertEqual(e.code, f'10{e.before[1:]}-{e.where}')

    def test_the_last_number_is_where_form_is(self):
        for e in ENTRIES:
            faces = held(e.term)
            around = [n for n in faces if n != 10 and 10 in faces[n]]
            branch = next(faces[c.n] for c in e.term if 10 in faces[c.n])
            if e.where in (1, 3):
                self.assertEqual((around, len(e.term) == 1), ([], e.where == 1), e.code)
                continue
            holder = min(around, key=lambda n: len(faces[n]))
            beside = faces[holder] - {holder, 10}
            self.assertEqual(9 in branch, e.where in (2, 4, 7), e.code)
            self.assertEqual(holder == 9, e.where == 2, e.code)
            self.assertEqual(bool(beside), e.where in (4, 6), e.code)

    def test_the_term_the_older_rule_misses(self):
        one = TERMS_10[MISSED]
        self.assertEqual((write(one.term), matula(one.term)), ('(((1)2)((4)3)5)(((10)7)((9)8)6)', 23 ** 2))
        self.assertEqual([e.code for e in ENTRIES if e.where == 7], [MISSED])

    def test_the_rule_reaches_all_of_system_11(self):
        found = carry_on([(e.code, e.term) for e in ENTRIES], elsewhere=True)
        self.assertEqual({matula(t) for _, _, t in found}, set(terms(11)))
        self.assertEqual(len(found), 4766)


class TestTable(unittest.TestCase):
    def test_system_9_terms_on_the_faces_tell_them_apart(self):
        faces = [below(matula(e.term)) for e in ENTRIES]
        self.assertEqual({sum(k for _, k in f) for f in faces}, {10})
        self.assertEqual(len({frozenset(m for m, _ in f) for f in faces}), 1842)
        self.assertTrue(all(CODES[m] in TERMS_9 for f in faces for m, _ in f))

    def test_flips_stay_in_system_10(self):
        self.assertTrue(all(CODES[m] in TERMS_10 for e in ENTRIES for m in flips(matula(e.term)).values()))

    def test_names_and_definitions(self):
        self.assertEqual(len({title(e) for e in ENTRIES}), 1842)
        self.assertEqual(title(TERMS_10[MISSED]), 'Idea Transference, Held in a Role, Facing Thought, Drawing on the Senses, Senses and Emotion Side by Side, '
                                                  'Drawing on Routines, Senses Filled by Form')
        self.assertEqual(len({define(e.term) for e in ENTRIES}), 1842)
        self.assertIn('Routines holds the enneazetton it makes with', define(TERMS_10['10T9-1-1-1-1-1-1'].term))

    def test_the_new_centre_pushes_the_others_down(self):
        self.assertEqual(NAMES[10], {1: NAMES[9][1], 2: 'Archetypal Knowledge', **{n + 1: NAMES[9][n] for n in range(2, 10)}})
        self.assertLessEqual(set(NAMES[10].values()), set(ROLES))
        said = {path: text for _, path, text in Words(TERMS_10[MISSED].term, 1, 3).relations()}
        self.assertEqual(said['1 -> 2 -> 3 -> 4'], 'the Host person, through the archetype, then the making, becomes part of the shared world')

    def test_ten_in_one_space(self):
        term = TERMS_10['10T1-3-3-3-3-3-3'].term
        self.assertEqual([[c.n for c in g] for g in groups(term)], [[1, 2], [3, 4], [5, 6, 7], [8, 9, 10]])
        self.assertEqual([(v.kind, v.images) for v in analyse(term).views], [('within', ((5, 6), (5, 7), (6, 7)))])

    def test_parts(self):
        self.assertEqual(Counter(part(e.term) for e in ENTRIES), {
            'closed-closed': 286, 'closed-open': 286, 'closed-bridge': 147, 'open-closed': 286, 'open-open': 286, 'open-bridge': 147, 'bridge': 404})

    def test_pages_are_current(self):
        found = pages()
        self.assertEqual({f'system10/{p.name}' for p in (DOCS / 'system10').iterdir()}, set(found) - {'SYSTEM10_TERMS.md'})
        self.assertEqual(len(found), 1 + 9 * 8)
        drawn = [line for text in found.values() for line in text.splitlines() if '](../figures/system10/' in line]
        self.assertEqual(sorted(drawn), sorted(f'![{e.code}](../figures/system10/{e.code}.svg)' for e in ENTRIES))
        self.assertLessEqual(max(text.count('\n### ') for name, text in found.items() if '-' in name), 68)
        self.assertEqual(sum(text.count('\n| **10T') for text in found.values()), 2 * 1842)      # once in a table, once defined
        for name, text in found.items():
            self.assertEqual(text, (DOCS / name).read_text(encoding='utf-8'), name)


if __name__ == '__main__':
    unittest.main()
