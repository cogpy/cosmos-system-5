import os
import unittest

from .interfaces import Words, analyse, centres, matula, parse, regenerative, relabel, write
from .matula import enumerate_matula_trees
from .simplex import TERMS
from .system5_terms import ENTRIES, SYSTEM_4, TERMS_5, page, place, without

# What Campbell drew: for each figure the nesting, the mode, and the labelled paths through the
# holes. Two readers transcribed the figures separately, without knowing the rule, and agreed.
# R1 and R2 of Term 3 are left out: their direction cannot be read from the scan.
DRAWN = {
    'S2 Fig 12': ('((1)2)', 1, {}),
    'S3 Fig 15': ('(((1)2)3)', 1, {}),
    'S3 Fig 16': ('((1)2)(3)', 1, {'R1': (1, 2, 3), 'R2': (3, 2, 1)}),
    'S3 Fig 18': ('(1)(2)(3)', 1, {}),
    'S4 T9 Fig 29': ('((((1)2)3)4)', 1, {}),
    'S4 T3 Fig 30': ('((4)3)((1)2)', 1, {'R3': (2, 3, 4), 'R4': (3, 2, 1), 'R5': (1, 2, 3, 4), 'R6': (4, 3, 2, 1)}),
    'S4 T6 Fig 31': ('((1)(2)(3)4)', 1, {'P1': (1, 4), 'P2': (2, 4), 'P3': (3, 4)}),
    'S4 T8R Fig 32': ('(((4)3)(2)1)', 2, {'R1': (4, 3, 2), 'R2': (2, 3, 4), 'P1': (4, 3, 1), 'P2': (2, 1)}),
    'S4 T4E Fig 36': ('((1)(2)3)(4)', 1, {'R1': (4, 3, 1), 'R2': (1, 3, 4), 'R3': (2, 3, 4)}),
    'S4 T4R Appendix 2-5': ('((1)(2)3)(4)', 2, {'R1': (4, 3, 2), 'R2': (1, 3, 4), 'R3': (2, 3, 4)}),
    'S4 T2E Fig 37': ('((4)3)(1)(2)', 1, {'R1': (4, 3, 1)}),
    'S4 T8E Fig 38': ('(((4)3)(1)2)', 1, {'R1': (4, 3, 1), 'R2': (1, 3, 4), 'P1': (4, 3, 2), 'P2': (1, 2)}),
    'S4 T5R Fig 39': ('(((2)1)3)(4)', 2, {'R1': (4, 3, 1, 2), 'R2': (2, 1, 3, 4)}),
    'S4 T1R Fig 41': ('(1)(2)(3)(4)', 2, {}),
    'S5 T9-1': ('(((((1)2)3)4)5)', 1, {}),
    'S5 T1-2': ('((5)4)(1)(2)(3)', 1, {'R1': (5, 4, 3), 'R2': (3, 4, 5), 'R3': (5, 4, 3, 2, 1)}),
    'S5 T-1': ('(1)(2)(3)(4)(5)', 1, {f'R{a},{b}': (a, b) for a in (3, 4, 5) for b in (3, 4, 5) if a != b}),
}


def drawn_labels(a):
    """Campbell labels a triad's own identities only where images stand on them; Fig 37's he leaves bare."""
    return {r.label: r.path for r in a.relations if r.kind not in ('identity', 'coalescence') or a.images}


class TestRule(unittest.TestCase):
    def test_every_labelled_path_he_drew(self):
        for figure, (text, lead, want) in DRAWN.items():
            self.assertEqual(drawn_labels(analyse(parse(text), lead)), want, figure)

    def test_projections_he_drew_without_labels(self):
        for text, want in (('((2)(3)1)', {(2, 1), (3, 1)}), ('(((3)(4)1)2)', {(3, 1, 2), (4, 1, 2)}),
                           ('((1)(2)(3)(4)5)', {(1, 5), (2, 5), (3, 5), (4, 5)})):
            self.assertEqual({r.path for r in analyse(parse(text)).relations}, want, text)

    def test_every_circuit_runs_from_l0_to_l0(self):
        for e in ENTRIES:
            innermost = {c.n for c in centres(e.term) if not c.inside}
            for r in analyse(e.term).relations:
                if r.kind == 'whole':
                    self.assertTrue({r.path[0], r.path[-1]} <= innermost, (e.code, r))
                if r.kind == 'projection':
                    self.assertIn(r.path[0], innermost)

    def test_projections_need_a_closed_term(self):
        for e in ENTRIES:
            inner = [c for c in centres(e.term) if not c.inside]
            count = sum(r.kind == 'projection' for r in analyse(e.term).relations)
            self.assertEqual(count, len(inner) if len(e.term) == 1 and len(inner) > 1 else 0, e.code)

    def test_regenerative_mode_swaps_1_and_2(self):
        for e in ENTRIES:
            swap = {1: 2, 2: 1}
            one = {(r.kind, r.path) for r in analyse(e.term).relations}
            two = {(r.kind, r.path) for r in analyse(regenerative(e.term), lead=2).relations}
            mapped = {(k, tuple(swap.get(n, n) for n in p)) for k, p in one}
            self.assertEqual({x for x in mapped if x[0] != 'bipolar'}, {x for x in two if x[0] != 'bipolar'}, e.code)

    def test_two_that_both_hold_something_coalesce_partly(self):
        """Term 3 is his only example. How deep each of them is makes no difference here."""
        for text, joined in (('((4)3)((1)2)', True), ('(((1)2)3)((5)4)', True), ('((1)(2)3)((5)4)', True), ('((1)2)(3)', False), ('(1)(2)', False)):
            found = [r for r in analyse(parse(text)).relations if r.kind == 'coalescence']
            self.assertEqual(len(found), 2 if joined else 0, text)
        deep = {r.label: (r.path, r.kind) for r in analyse(parse('(((1)2)3)((5)4)')).relations}
        self.assertEqual(deep, {'R1': ((4, 3), 'coalescence'), 'R2': ((3, 4), 'coalescence'), 'R3': ((3, 4, 5), 'transfer'), 'R4': ((4, 3, 2, 1), 'transfer'),
                                'R5': ((1, 2, 3, 4, 5), 'whole'), 'R6': ((5, 4, 3, 2, 1), 'whole')})

    def test_brackets(self):
        self.assertEqual(write(parse('(1)((4)3)(2)')), '((4)3)(1)(2)')
        for bad in ('((1)2', '(1)2', '(a)'):
            with self.assertRaises(ValueError):
                parse(bad)


class TestSystem5(unittest.TestCase):
    # What Campbell drew, with his own numbers. He gave the last one no code.
    HIS = {'5T9-1': '(((((1)2)3)4)5)', '5T1-1': '((1)(2)(3)(4)5)', '5T1-2': '((5)4)(1)(2)(3)', '5T1-3': '(1)(2)(3)(4)(5)'}

    def test_all_20_terms_once(self):
        self.assertEqual(len(TERMS_5), 20)
        self.assertEqual({matula(e.term) for e in ENTRIES}, {t.matula for t in enumerate_matula_trees(6)})
        for e in ENTRIES:
            self.assertEqual(sorted(c.n for c in centres(e.term)), [1, 2, 3, 4, 5], e.code)

    def test_system_4_table(self):
        self.assertEqual({k: matula(parse(t)) for k, t in SYSTEM_4.items()}, TERMS)

    def test_campbells_own_terms(self):
        self.assertEqual({e.code for e in ENTRIES if e.nesting_by == 'Campbell'}, set(self.HIS))
        for code, text in self.HIS.items():
            self.assertEqual(write(TERMS_5[code].term), text)

    def test_first_number_is_the_term_left_without_form(self):
        for e in ENTRIES:
            self.assertEqual(write(without(e.term, 5)), write(parse(SYSTEM_4[e.function])), e.code)

    def test_only_form_can_be_the_centre_taken_away(self):
        """For the three terms he drew and coded: T9-1, T1-1, T1-2 must leave Terms 9, 1, 1."""
        by_nesting = {write(parse(t)): k for k, t in SYSTEM_4.items()}
        coded = [t for code, t in self.HIS.items() if code != '5T1-3']
        for n in range(1, 6):
            left = [by_nesting.get(write(relabel(without(parse(t), n), {m: m - 1 for m in range(n + 1, 6)}))) for t in coded]
            self.assertEqual(left == [9, 1, 1], n == 5, (n, left))

    def test_term_2_apart_repeats_a_shape(self):
        self.assertEqual(matula(place(2, 3)), matula(place(1, 2)))
        self.assertNotIn('5T2-3', TERMS_5)

    def test_three_terms_have_virtual_images(self):
        """'There are 20 Terms in System 5 and three of them have virtual images.' He does not name the third."""
        self.assertEqual({e.code: len(analyse(e.term).images) for e in ENTRIES if analyse(e.term).images},
                         {'5T1-2': 1, '5T1-3': 3, '5T4-3': 2})

    def test_words(self):
        said = {label: text for label, _, text in Words(TERMS_5['5T1-2'].term, function=1).relations()}
        self.assertEqual(said['R2'], 'felt need, through routines, is directed toward behaviour')
        said = {label: text for label, _, text in Words(TERMS_5['5T5-2'].term, function=5).relations()}
        self.assertTrue(said['R5'].endswith('takes form in behaviour'))
        self.assertEqual(said['R1, R2'], 'Routines(4) and Emotional Knowledge(3) balance each other where they join. No direction is drawn')

    def test_regenerative_mode_only_where_he_gives_one(self):
        for e in ENTRIES:
            told = any('regenerative' in line for line in Words(e.term, function=e.function).notes())
            self.assertEqual(told, e.function not in (3, 6, 9), e.code)

    def test_page_is_current(self):
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, '..', 'docs', 'SYSTEM5_TERMS.md'), encoding='utf-8') as f:
            self.assertEqual(f.read(), page())


if __name__ == '__main__':
    unittest.main()
