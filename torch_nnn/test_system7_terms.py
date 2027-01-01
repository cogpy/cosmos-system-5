"""python -m unittest torch_nnn.test_system7_terms"""

import unittest
from collections import Counter
from pathlib import Path

from .algebra import kind
from .faces import CODES, TERMS, below, define, held
from .flips import flips, group, terms
from .interfaces import NAMES, Words, centres, matula
from .system5_terms import ENTRIES as SYSTEM_5
from .system6_terms import ENTRIES as SYSTEM_6
from .system6_terms import TERMS_6
from .system7_page import counting, pages
from .system7_terms import ENTRIES, TERMS_7, carry_on, title

ROOT = Path(__file__).resolve().parent.parent


class TestRule(unittest.TestCase):
    def test_it_is_the_rule_of_system_6(self):
        found = [(f'6{code[1:]}-{where}', matula(t)) for code, where, t in carry_on([(e.code, e.term) for e in SYSTEM_5])]
        self.assertEqual(found, [(e.code, matula(e.term)) for e in SYSTEM_6])

    def test_every_nesting_of_seven_once(self):
        self.assertEqual(sorted(matula(e.term) for e in ENTRIES), sorted(terms(7)))
        self.assertEqual((len(ENTRIES), len(TERMS_7)), (115, 115))
        self.assertEqual(Counter(kind(matula(e.term)) for e in ENTRIES), {'closed': 48, 'open': 48, 'bridge': 19})

    def test_the_code_is_the_system_6_term_left_without_form(self):
        for e in ENTRIES:
            self.assertEqual(sorted(c.n for c in centres(e.term)), [1, 2, 3, 4, 5, 6, 7])
            left = {n: f - {7} for n, f in held(e.term).items() if n != 7}
            self.assertEqual(left, held(TERMS_6[e.before].term), e.code)
            self.assertEqual(e.code, f'7{e.before[1:]}-{e.where}')

    def test_the_last_number_is_where_form_is(self):
        for e in ENTRIES:
            holds_form = {n for n, f in held(e.term).items() if 7 in f and n != 7}
            smallest = min(holds_form, key=lambda n: len(held(e.term)[n]), default=0)
            if e.where == 1:
                self.assertEqual([c.n for c in e.term], [7])
            else:
                self.assertEqual(smallest, {2: 6, 3: 0, 4: 5}[e.where], e.code)
        self.assertEqual(Counter(e.where for e in ENTRIES), {1: 48, 2: 22, 3: 40, 4: 5})

    def test_it_runs_out_at_system_8(self):
        eight = carry_on([(e.code, e.term) for e in ENTRIES])
        self.assertEqual(set(terms(8)) - {matula(t) for _, _, t in eight}, {3 ** 4, 11 * 11, 11 * 17, 17 * 17})


class TestTable(unittest.TestCase):
    def test_system_6_terms_on_the_faces_tell_them_apart(self):
        faces = [below(matula(e.term)) for e in ENTRIES]
        self.assertEqual({sum(k for _, k in f) for f in faces}, {7})
        self.assertEqual(len({frozenset(m for m, _ in f) for f in faces}), 115)
        for e, f in zip(ENTRIES, faces):
            self.assertIn(e.before, [CODES[m] for m, _ in f])
            self.assertTrue(all(CODES[m] in TERMS_6 for m, _ in f))

    def test_flips_stay_in_system_7_and_make_23_groups(self):
        for e in ENTRIES:
            self.assertTrue(all(CODES[m] in TERMS_7 for m in flips(matula(e.term)).values()))
        self.assertEqual(len({frozenset(group(matula(e.term))) for e in ENTRIES}), 23)

    def test_definitions(self):
        self.assertEqual(len({define(e.term) for e in ENTRIES}), 115)
        self.assertEqual(TERMS['7T9-1-1-1'][0], TERMS_7['7T9-1-1-1'].term)
        self.assertIn('Routines holds the hexatheron it makes with', define(TERMS_7['7T9-1-1-1'].term))

    def test_the_new_centre_breaks_out_at_2_and_pushes_the_others_down(self):
        self.assertEqual(NAMES[7], {1: NAMES[6][1], 2: 'Virtual Knowledge', **{n + 1: NAMES[6][n] for n in range(2, 7)}})
        self.assertEqual(NAMES[4], {1: NAMES[3][1], 2: 'Knowledge', **{n + 1: NAMES[3][n] for n in (2, 3)}})

    def test_emotional_knowledge_stays_next_to_routines(self):
        for n in (5, 6, 7):
            self.assertEqual((NAMES[n][n - 2], NAMES[n][n - 1]), ('Emotional Knowledge', 'Routines'))

    def test_campbells_codes_count_by_form(self):
        self.assertIn('for 6 terms of nine by Form and 5 by (2)', counting())

    def test_every_term_has_a_name_of_its_own(self):
        self.assertEqual(len({title(e) for e in ENTRIES}), 115)
        self.assertEqual(title(TERMS_7['7T4-2-2-1']), 'Organized Input, Drawing on Emotion Round Routines, Within the Body')

    def test_words(self):
        said = {label: text for label, _, text in Words(TERMS_7['7T4-2-2-1'].term, 1, 4).relations()}
        self.assertEqual(said['R3'], 'Conceptual Knowledge(3) assimilates Routines(6) by way of Somatic Knowledge(4)')
        self.assertEqual(said['R6'], 'what is willed, through concepts, then the sense of the body, then emotion, is directed to a routine')
        self.assertIn('as one, relate from within each', ' '.join(Words(TERMS_7['7T1-3-3-3'].term, 1, 1).notes()))

    def test_pages_are_current(self):
        found = pages()
        self.assertEqual({p.name for p in (ROOT / 'docs' / 'system7').iterdir()}, {f'T{k}.md' for k in range(1, 10)})
        self.assertEqual(sum(text.count('](../figures/system7/') for text in found.values()), 115)
        for name, text in found.items():
            self.assertEqual(text, (ROOT / 'docs' / name).read_text(encoding='utf-8'), name)


if __name__ == '__main__':
    unittest.main()
