import os
import re
import sys
import unittest
from xml.etree import ElementTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))

import term_diagrams as td  # noqa: E402

from .interfaces import analyse, centres, parse, regenerative  # noqa: E402
from .system5_terms import ENTRIES, SYSTEM_4  # noqa: E402
from .system6_terms import ENTRIES as SYSTEM_6  # noqa: E402

LOWER = ['((1)2)', '(1)(2)', '(((1)2)3)', '((1)2)(3)', '((2)(3)1)', '(1)(2)(3)']


def words_in(svg):
    root = ElementTree.fromstring(svg)
    return [''.join(t.itertext()) for t in root.iter('{http://www.w3.org/2000/svg}text')]


class TestDrawings(unittest.TestCase):
    def every(self):
        for text in LOWER:
            yield text, parse(text), 1
        for text in SYSTEM_4.values():
            yield text, parse(text), 1
            yield text + ' R', regenerative(parse(text)), 2
        for e in ENTRIES + SYSTEM_6:
            yield e.code, e.term, 1
            yield e.code + ' R', regenerative(e.term), 2

    def test_systems_2_to_6_in_both_modes(self):
        for name, term, lead in self.every():
            seen = words_in(td.figure(term, 'x', lead))
            for c in centres(term):
                self.assertEqual(seen.count(str(c.n)), 2, f'{name}: centre {c.n} once in each view')
            for r in analyse(term, lead).relations:
                shown = r.label in seen
                if r.kind == 'identity':
                    continue
                if name.split()[0] in ('((2)(3)1)', SYSTEM_4[7]) and r.kind == 'projection':
                    continue                               # he puts no letters on these two arrows
                self.assertTrue(shown, f'{name}: {r.label} is not on the drawing')

    def test_same_term_same_drawing(self):
        for e in ENTRIES + SYSTEM_6:
            self.assertEqual(td.figure(e.term, e.name), td.figure(e.term, e.name))

    def test_nothing_outside_the_frame(self):
        for name, term, lead in self.every():
            box = td.active(term, lead).box
            self.assertTrue(all(abs(v) < 1500 for v in box), (name, box))

    def test_saved_figures_are_current(self):
        for system, entries in (('system5', ENTRIES), ('system6', SYSTEM_6)):
            folder = os.path.join(HERE, '..', 'docs', 'figures', system)
            self.assertEqual(sorted(os.listdir(folder)), sorted(f'{e.code}.svg' for e in entries))
            for e in entries:
                with open(os.path.join(folder, f'{e.code}.svg')) as f:
                    self.assertEqual(f.read(), td.figure(e.term, f'{e.code} {e.name}'), e.code)

    def test_ids_used_are_defined(self):
        svg = td.figure(ENTRIES[0].term)
        self.assertLessEqual(set(re.findall(r'url\(#(\w+)\)', ''.join(td.figure(e.term) for e in ENTRIES + SYSTEM_6))), set(re.findall(r'id="(\w+)"', svg)))


if __name__ == '__main__':
    unittest.main()
