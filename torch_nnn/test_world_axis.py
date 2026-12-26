"""python -m unittest torch_nnn.test_world_axis"""

import unittest
from pathlib import Path

from .faces import CODES, TERMS
from .flips import group, terms
from .interfaces import centres, matula
from .system9_terms import ENTRIES
from .world_axis import BY_NUMBER, MOTIFS, branches, every, hold, layers, shown, upside_down
from .world_axis_page import page

NINE = [matula(e.term) for e in ENTRIES]


class TestReading(unittest.TestCase):
    def test_the_tree_from_the_number_is_the_term(self):
        for t, _ in TERMS.values():
            m = matula(t)
            self.assertEqual(len(branches(m)), len(t))
            self.assertEqual(layers(m), max(c.height for c in t))
            self.assertEqual(sorted(every(m)), sorted(matula(c.inside) for c in centres(t)))
            self.assertEqual(hold(*branches(m)), m)

    def test_how_many_terms_show_each(self):
        self.assertEqual({x.number: sum(map(x.shows, NINE)) for x in MOTIFS}, {
            65: 1, 221: 46, 224: 95, 244: 1, 246: 4, 249: 246, 257: 94, 260: 385, 261: 233, 264: 239, 266: 117})
        self.assertEqual(list(BY_NUMBER), sorted(BY_NUMBER))

    def test_known_forms(self):
        found = {code: shown(matula(TERMS[code][0])) for code in ('T9', 'T8', 'T7', 'T6', 'T3', 'T1', '9T9-1-1-1-1-1', '9T1-3-3-3-3-3')}
        self.assertEqual(found, {'T9': [65], 'T8': [261], 'T7': [249], 'T6': [257], 'T3': [264], 'T1': [221],
                                 '9T9-1-1-1-1-1': [65], '9T1-3-3-3-3-3': [246]})

    def test_the_two_ends(self):
        self.assertEqual([CODES[m] for m in NINE if layers(m) == 9], ['9T9-1-1-1-1-1'])
        self.assertEqual([CODES[m] for m in NINE if layers(m) == 1], ['9T1-3-3-3-3-3'])


class TestUpsideDown(unittest.TestCase):
    def test_turning_back(self):
        for n in range(1, 10):
            for m in terms(n):
                if len(branches(m)) == 1:
                    for over in upside_down(m):
                        self.assertEqual(len(branches(over)), 1)
                        self.assertIn(m, upside_down(over))
                        self.assertIn(over, group(m))           # flips get there too

    def test_only_single_columns(self):
        with self.assertRaises(ValueError):
            upside_down(4)

    def test_known_ones(self):
        chain = matula(TERMS['9T9-1-1-1-1-1'][0])
        self.assertEqual(upside_down(chain), [chain])
        self.assertEqual([CODES[x] for x in upside_down(matula(TERMS['9T6-1-1-1-1-1'][0]))], ['9T9-1-1-3-3-1'])
        single = [m for m in NINE if len(branches(m)) == 1]
        self.assertEqual((len(single), sum(m in upside_down(m) for m in single), sum(upside_down(m) == [m] for m in single)), (286, 149, 8))


class TestPage(unittest.TestCase):
    def test_page_is_current(self):
        self.assertEqual(page(), (Path(__file__).resolve().parent.parent / 'docs' / 'WORLD_AXIS.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
