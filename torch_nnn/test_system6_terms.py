import os
import unittest

from .algebra import kind
from .interfaces import analyse, centres, matula, parse
from .matula import enumerate_matula_trees
from .system5_terms import TERMS_5, without
from .system6_terms import ENTRIES, TERMS_6, page, typescript

HERE = os.path.dirname(os.path.abspath(__file__))


class TestSystem6(unittest.TestCase):
    def test_all_48_nestings_once(self):
        self.assertEqual(sorted(matula(e.term) for e in ENTRIES), sorted(t.matula for t in enumerate_matula_trees(7)))
        self.assertEqual(len(TERMS_6), 48)
        self.assertEqual(len({e.name for e in ENTRIES}), 48)

    def test_code_is_the_system_5_term_left_without_form(self):
        for e in ENTRIES:
            self.assertEqual(sorted(c.n for c in centres(e.term)), [1, 2, 3, 4, 5, 6])
            before = TERMS_5[e.before]
            self.assertEqual(matula(without(e.term, 6)), matula(before.term), e.code)

    def test_last_number_is_where_form_is(self):
        def holder(term, over=0):
            for c in term:
                if c.n == 6:
                    return over
                inside = holder(c.inside, c.n)
                if inside is not None:
                    return inside
            return None
        for e in ENTRIES:
            place = e.places[1]
            if place == 1:
                self.assertEqual([c.n for c in e.term], [6])
            else:
                self.assertEqual(holder(e.term), {2: 5, 3: 0, 4: 4}[place], e.code)
        self.assertEqual([sum(e.places[1] == p for e in ENTRIES) for p in (1, 2, 3, 4)], [20, 10, 17, 1])

    def test_apart_placings_left_out_repeat_a_nesting(self):
        for left_out, kept in (('5T1-2', '6T1-3-2'), ('5T4-2', '6T4-3-2'), ('5T5-2', '6T5-3-2')):
            self.assertEqual(matula(TERMS_5[left_out].term + parse('(6)')), matula(TERMS_6[kept].term))

    def test_the_eight_bridges(self):
        self.assertEqual([e.code for e in ENTRIES if kind(matula(e.term)) == 'bridge'],
                         ['6T4-2-2', '6T5-2-2', '6T3-3-2', '6T6-3-2', '6T7-3-2', '6T8-3-2', '6T9-3-2', '6T4-2-4'])
        self.assertEqual(matula(TERMS_6['6T4-2-2'].term), 35)

    def test_projections_only_from_closed_terms_one_for_each_innermost_centre(self):
        for e in ENTRIES:
            seen = [r for r in analyse(e.term).relations if r.kind == 'projection']
            ends = [c for c in centres(e.term) if not c.inside]
            chain = len(ends) == 1                               # Universal Hierarchy: the one path has no letter
            self.assertEqual(len(seen), len(ends) if len(e.term) == 1 and not chain else 0, e.code)

    def test_circuits_between_innermost_centres(self):
        for e in ENTRIES:
            ends = {c.n for c in centres(e.term) if not c.inside}
            for r in analyse(e.term).relations:
                if r.kind == 'whole':
                    self.assertTrue({r.path[0], r.path[-1]} <= ends, (e.code, r))
                    self.assertEqual(len(set(r.path)), len(r.path), (e.code, r))

    def test_a_triad_of_holders_answers_both_ways(self):
        paths = {r.path for r in analyse(TERMS_6['6T3-3-2'].term).relations if r.kind == 'whole'}
        self.assertEqual(len(paths), 6)
        self.assertEqual({p[::-1] for p in paths}, paths)

    def test_the_circuits_that_stay_inside_form_are_those_of_system_5(self):
        def wholes(term):
            return {(r.label, r.path, r.kind) for r in analyse(term).relations if r.kind != 'projection'}
        for e in ENTRIES:
            if e.places[1] == 1:
                self.assertEqual(wholes(e.term), wholes(TERMS_5[e.before].term), e.code)

    def test_virtual_images_only_where_system_5_has_that_arrangement(self):
        self.assertEqual([e.code for e in ENTRIES if analyse(e.term).images],
                         ['6T1-2-1', '6T1-3-1', '6T4-3-1', '6T1-3-2', '6T4-3-2', '6T3-3-3', '6T4-3-3', '6T5-3-3'])

    def test_page_is_current(self):
        with open(os.path.join(HERE, '..', 'docs', 'SYSTEM6_TERMS.md')) as f:
            self.assertEqual(f.read(), page())

    def test_the_services_use_these_names(self):
        with open(os.path.join(HERE, '..', 'cognitive-core', 'shared-libraries', 'src', 'system6-terms.ts')) as f:
            self.assertEqual(f.read(), typescript())


if __name__ == '__main__':
    unittest.main()
