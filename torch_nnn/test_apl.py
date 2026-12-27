"""python -m unittest torch_nnn.test_apl"""

import re
import unittest
from pathlib import Path

from .algebra import kind
from .apl import CODES, GROUPS, LARGER, TITLES, atoms, chance, choices, holders, nest, score, sequence_name, shapes, term, tops
from .apl_page import page
from .interfaces import centres, matula, write

# The first pattern of each sequence, from the index of the book
FIRST = [1, 2, 8, 12, 16, 21, 28, 35, 41, 49, 58, 67, 75, 80, 87, 95, 104, 110,
         119, 127, 136, 146, 153, 159, 169, 179, 190, 197, 205, 209, 214, 221, 226, 233, 241, 249]
ROOT = Path(__file__).resolve().parent.parent


class TestData(unittest.TestCase):
    def test_sequences(self):
        self.assertEqual([g.patterns[0] for g in GROUPS], FIRST)
        self.assertEqual([p for g in GROUPS for p in g.patterns], list(range(1, 254)))
        self.assertEqual([sum(g.category == c for g in GROUPS) for c in ('Towns', 'Buildings', 'Construction')], [15, 13, 8])

    def test_links_read_from_the_pages(self):
        # Pattern 159 opens by naming 107, 106, 109 and 116; 160 names it, and it closes with 180
        self.assertLessEqual({106, 107, 109, 116}, set(LARGER[159]))
        self.assertIn(159, LARGER[180])
        self.assertEqual(TITLES[159], 'LIGHT ON TWO SIDES OF EVERY ROOM')

    def test_misprinted_and_lost_references(self):
        self.assertIn(3, LARGER[17])        # page 3 prints RING ROADS (7)
        self.assertIn(12, LARGER[13])       # page 12 prints SUBCULTURE BOUNDARY (3)
        self.assertIn(97, LARGER[166])      # GALLERY SURROUND (166) has no link on page 97

    def test_larger_is_always_earlier(self):
        self.assertTrue(all(m < n for n, found in LARGER.items() for m in found))


class TestTerms(unittest.TestCase):
    def test_every_pattern_is_placed_once(self):
        for g in GROUPS:
            self.assertEqual(sorted(c.n for c in centres(term(g.patterns))), list(g.patterns))

    def test_known_terms(self):
        self.assertEqual(write(term(GROUPS[2].patterns)), '(((11)10)(9)8)')
        self.assertEqual(CODES[matula(term(GROUPS[28].patterns))][0], 'T9')     # 205 to 208, each in the one before
        self.assertEqual(CODES[matula(term(GROUPS[4].patterns))][0], '5T4-3')

    def test_small_sequences_have_a_name(self):
        for g in GROUPS:
            if 4 <= len(g.patterns) <= 10:
                self.assertTrue(all(m in CODES for m in shapes(g.patterns)), g.heading)

    def test_the_seven_with_seven_patterns(self):
        found = {g.number: CODES[matula(term(g.patterns))] for g in GROUPS if len(g.patterns) == 7}
        self.assertEqual({n: code for n, (code, _) in found.items()}, {
            6: '7T3-3-3-3', 7: '7T7-1-1-3', 14: '7T3-1-3-3', 22: '7T7-3-2-1', 27: '7T8-1-3-3', 31: '7T5-1-3-1', 33: '7T3-3-3-3'})
        self.assertEqual(found[22][1], 'Quantized Memory, Facing Emotion, Drawing on Routines, Within the Body')
        self.assertEqual([len(shapes(GROUPS[n - 1].patterns)) for n in (6, 33)], [1, 1])      # the links allow no other

    def test_the_seven_with_eight_patterns(self):
        self.assertEqual({g.number: CODES[matula(term(g.patterns))][0] for g in GROUPS if len(g.patterns) == 8}, {
            9: '8T3-3-3-3-2', 12: '8T6-3-3-3-1', 15: '8T3-3-3-3-3', 19: '8T8-3-1-1-1', 28: '8T5-3-3-3-1',
            34: '8T5-3-3-3-3', 35: '8T9-3-3-3-2'})

    def test_the_five_with_nine_patterns(self):
        self.assertEqual({g.number: CODES[matula(term(g.patterns))][0] for g in GROUPS if len(g.patterns) == 9}, {
            10: '9T3-1-1-1-1-3', 11: '9T8-3-2-2-4-3', 16: '9T5-3-1-1-3-1', 18: '9T5-2-2-3-3-2', 20: '9T9-1-1-1-3-1'})

    def test_the_three_with_ten_patterns(self):
        self.assertEqual({g.number: CODES[matula(term(g.patterns))][0] for g in GROUPS if len(g.patterns) == 10}, {
            21: '10T5-2-1-1-3-3-3', 24: '10T4-2-2-3-2-1-1', 25: '10T8-1-1-1-1-3-2'})

    def test_closed_is_settled_by_the_links(self):
        """One top makes every choice closed, and more than one makes none closed."""
        for g in GROUPS[1:]:
            kinds = {kind(m) for m in shapes(g.patterns)}
            self.assertEqual(kinds == {'closed'}, len(tops(g.patterns)) == 1, g.heading)
            self.assertTrue(kinds == {'closed'} or 'closed' not in kinds, g.heading)

    def test_open_or_bridge_is_unsettled_in_four(self):
        self.assertEqual([g.number for g in GROUPS if len({kind(m) for m in shapes(g.patterns)}) > 1], [8, 18, 25, 36])

    def test_choices_follow_the_links(self):
        for g in GROUPS:
            held = holders(g.patterns)
            for choice in choices(g.patterns):
                self.assertTrue(all(q in held[p] if q else not held[p] for p, q in choice.items()))
                break


class TestAgainstChance(unittest.TestCase):
    def test_no_random_cut_does_as_well(self):
        real = score([g.patterns for g in GROUPS])
        self.assertEqual(real, (307, 17))
        cuts = chance(2000, seed=7)
        self.assertLess(max(c.links for c in cuts), real.links)
        self.assertLess(max(c.closed for c in cuts), real.closed)

    def test_score_agrees_with_the_definitions(self):
        for groups in ([g.patterns for g in GROUPS], [range(1, 100), range(100, 101), range(101, 254)]):
            links = sum(len(h) for g in groups for h in holders(g).values())
            closed = sum(len(tops(g)) == 1 and len(g) > 1 for g in groups)
            self.assertEqual(score(groups), (links, closed))


class TestAtoms(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / 'atomspace' / 'apl_terms.scm').read_text(encoding='utf-8')

    def said(self, predicate):
        """What the file says with a predicate, as pairs of names."""
        found = re.findall(rf'"{predicate}"\)\n  \(ListLink \(ConceptNode "([^"]+)"\) \(ConceptNode "([^"]+)"\)', self.text)
        self.assertEqual(len(found), self.text.count(f'"{predicate}"'))
        return found

    def test_file_is_current(self):
        found = atoms()
        self.assertTrue(self.text.endswith('\n\n' + '\n'.join(found) + '\n'))
        self.assertIn(f'{len(found)} atoms.', self.text)
        self.assertEqual(len(found), len(set(found)))

    def test_what_the_links_settle(self):
        inside = [(f'Pattern-{p}', f'Pattern-{q}') for g in GROUPS for p, h in holders(g.patterns).items() for q in h]
        self.assertEqual(self.said('helps-complete'), inside)
        self.assertEqual(self.said('top-of'), [(f'Pattern-{p}', sequence_name(g)) for g in GROUPS for p in tops(g.patterns)])
        settled = {a: b for a, b in self.said('has-kind') if a.startswith('Sequence-')}
        self.assertEqual(sum(k == 'closed' for k in settled.values()), 17)
        self.assertEqual({sequence_name(g) for g in GROUPS} - set(settled), {sequence_name(GROUPS[n - 1]) for n in (8, 18, 25, 36)})

    def test_the_nearest_reading_rebuilds_the_terms(self):
        holder = {int(a[8:]): int(b[8:]) for a, b in self.said('nearest-holder')}
        given = dict(self.said('nearest-term'))
        for g in GROUPS:
            built = nest({p: holder.get(p, 0) for p in g.patterns})
            self.assertEqual(given[sequence_name(g)], f'matula:{matula(built)}')


class TestWhole(unittest.TestCase):
    def test_two_tops(self):
        self.assertEqual(tops(range(1, 254)), [1, 18])
        whole = nest({n: max(h) if h else 0 for n, h in LARGER.items()})
        self.assertEqual([sum(1 for _ in centres((c,))) for c in whole], [252, 1])

    def test_page_is_current(self):
        self.assertEqual(page(), (ROOT / 'docs' / 'APL_TERMS.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
