"""python -m unittest torch_nnn.test_pattern_fit"""

import unittest
from pathlib import Path

from .operations import OPERATIONS
from .pattern_fit import (
    _DATA, ASPECTS, CHART_ORDER, PAIRINGS, PATTERNS, PLACE, READERS_7, all_pairings, choices, line_score, mirror, particular,
    readers_who_found, scores, universal,
)
from .pattern_page import SETTLED, page

ROOT = Path(__file__).parent.parent


class Chart(unittest.TestCase):
    def test_it_has_49_patterns_and_the_readers_saw_them_all(self):
        self.assertEqual(len(PLACE), 49)
        self.assertEqual(set(PLACE), set(_DATA['cells']))
        self.assertEqual(sorted(CHART_ORDER), sorted(ASPECTS))
        self.assertEqual(PATTERNS['Polarity']['Rhythm'], 'Swing')          # Winton's own example: Rhythm on top
        for name in PLACE:
            for reader in choices(name):
                self.assertEqual(len(set(reader)), 3)
                self.assertTrue({o for law in reader for o in law} <= set(OPERATIONS))

    def test_the_universal_patterns_are_each_aspect_with_itself(self):
        self.assertEqual(universal(), [PATTERNS[a][a] for a in CHART_ORDER])
        self.assertEqual(set(universal(ASPECTS)), set(universal()))

    def test_the_other_42_go_in_seven_cycles(self):
        for order in (CHART_ORDER, ASPECTS):
            found = [names for _, names in particular(order)]
            self.assertEqual([len(names) for names in found], [6] * 7)
            self.assertEqual({n for names in found for n in names} | set(universal()), set(PLACE))

    def test_each_pattern_stands_opposite_its_mirror_image(self):
        for _, names in particular():
            for one, other in zip(names, names[3:]):
                self.assertEqual(PLACE[other], tuple(mirror(a) for a in PLACE[one]))

    def test_two_orders_share_the_mirror_and_two_cycles(self):
        self.assertEqual({a: mirror(a) for a in ASPECTS}, {a: mirror(a, ASPECTS) for a in ASPECTS})
        self.assertEqual([mirror(a) for a in ('Source', 'Dynamics', 'Creativity', 'Exchange')],
                         ['Rhythm', 'Polarity', 'Structure', 'Exchange'])
        here, there = ({frozenset(names) for _, names in particular(o)} for o in (CHART_ORDER, ASPECTS))
        without_ends = {c for c in here if not {'Source', 'Rhythm'} & {a for n in c for a in PLACE[n]}}
        self.assertEqual(here & there, without_ends)
        self.assertEqual(len(without_ends), 2)


class Fit(unittest.TestCase):
    def test_pairings_use_every_operation_once(self):
        for pairing in PAIRINGS.values():
            self.assertEqual(sorted(pairing.values()), sorted(OPERATIONS))
        self.assertEqual(len(all_pairings()), 5040)

    def test_scores(self):
        self.assertEqual(scores(), {
            'list': {'seven': (266, 21), 'cells': (59, 115), 'lines': (466, 122)},
            'table': {'seven': (243, 65), 'cells': (59, 115), 'lines': (521, 11)},
            'readers': {'seven': (328, 1), 'cells': (66, 53), 'lines': (498, 44)},
        })

    def test_every_reader_of_the_seven_put_the_same_pairing_first(self):
        signs = _DATA['operations']
        for ratings in _DATA['seven']:
            best = max(all_pairings(), key=lambda p: sum(ratings[a][signs.index(p[a])] for a in ASPECTS))
            self.assertEqual(best, PAIRINGS['readers'])
        self.assertEqual(READERS_7, 6)

    def test_what_the_page_calls_settled(self):
        self.assertEqual(SETTLED, {'Source': '1', 'Creativity': '′', 'Dynamics': '∘', 'Rhythm': 'μ'})
        found = {n for n in PLACE if readers_who_found(n, PAIRINGS['list']) == 4}
        self.assertEqual(found, {'Void', 'Pulse', 'Enantiodromia', 'Repetition'})
        self.assertGreater(max(map(line_score, all_pairings())), line_score(PAIRINGS['table']))   # none of the three is best

    def test_page_is_current(self):
        self.assertEqual((ROOT / 'docs' / 'SEVEN_OPERATIONS.md').read_text(encoding='utf-8'), page())


if __name__ == '__main__':
    unittest.main()
