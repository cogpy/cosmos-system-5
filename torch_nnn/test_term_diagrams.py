"""python -m unittest torch_nnn.test_term_diagrams"""
# Systems 8 and 9 have the same checks in modules of their own, so that they can run side by side.

import math
import os
import re
import sys
import unittest
from functools import lru_cache
from xml.etree import ElementTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))

import term_diagrams as td  # noqa: E402
import term_engine as te  # noqa: E402

from .interfaces import NAMES, Words, analyse, centres, parse, regenerative  # noqa: E402
from .system4_terms import ENTRIES as SYSTEM_4_ENTRIES  # noqa: E402
from .system5_terms import ENTRIES, SYSTEM_4  # noqa: E402
from .system6_terms import ENTRIES as SYSTEM_6  # noqa: E402
from .system7_terms import ENTRIES as SYSTEM_7  # noqa: E402
from .system7_terms import title  # noqa: E402

SVG = '{http://www.w3.org/2000/svg}'
LOWER = ['((1)2)', '(1)(2)', '(((1)2)3)', '((1)2)(3)', '((2)(3)1)', '(1)(2)(3)']


@lru_cache(None)
def figure(term, lead=1):
    return td.figure(term, 'x', lead, act=drawn(term, lead).d)


@lru_cache(None)
def drawn(term, lead):
    scene = te.Scene(term, lead)
    scene.draw()
    return scene


def words_in(svg):
    return [''.join(t.itertext()) for t in ElementTree.fromstring(svg).iter(SVG + 'text')]


def matrix(text):
    """The scale of a transform, and nothing else: turning and moving do not change a size."""
    return math.prod(float(s) for s in re.findall(r'scale\(([\d.]+)\)', text or '')) if text else 1.0


def blocks(svg):
    """Every interface and opening as drawn: kind, depth, length."""
    out = []

    def go(e, k):
        k *= matrix(e.get('transform'))
        fill = e.get('fill') or ''
        if e.tag == SVG + 'ellipse' and ('#hole' in fill or '#ring' in fill):
            out.append(('opening' if '#hole' in fill else 'ring', round(2 * float(e.get('rx')) * k), round(2 * float(e.get('ry')) * k)))
        elif re.search(r'#(front|behind)', fill):
            d = e.get('points') or e.get('d')
            xs, ys = [], []
            for c, a in re.findall(r'([MQV]|^|(?<= ))([-\d.,\s]+)', d) if e.get('d') else [('', d)]:
                v = [float(x) for x in re.findall(r'-?\d+\.?\d*', a)]
                if c == 'V':
                    ys += v
                else:
                    xs += v[::2]
                    ys += v[1::2]
            out.append(('plate', round((max(xs) - min(xs)) * k), round((max(ys) - min(ys)) * k)))
        for c in e:
            go(c, k)
    go(ElementTree.fromstring(svg), 1.0)
    return out


def shapes(scene):
    """The outline of the block of each centre."""
    out = {}
    for r in ([scene.walls] if scene.walls else []) + (scene.top.runs() if scene.top else []):
        for j, k in enumerate(r.ks):
            ring = r.ring and j == len(r.ks) - 1
            half = te.LONG if ring else te.H / 2
            out[k] = [r.frame.at(*p) for p in te.box(r.near(j), -half, r.near(j) + (2 * te.RING if ring else te.W), half)]
    return out


class TestDrawings(unittest.TestCase):
    saved = (('system4', SYSTEM_4_ENTRIES, lambda e: e.name), ('system5', ENTRIES, lambda e: e.name), ('system6', SYSTEM_6, lambda e: e.name), ('system7', SYSTEM_7, title))

    def every(self):
        for text in LOWER:
            yield text, parse(text), 1
        for text in SYSTEM_4.values():
            yield text, parse(text), 1
            yield text + ' R', regenerative(parse(text)), 2
        for e in (*ENTRIES, *SYSTEM_6, *SYSTEM_7):
            yield e.code, e.term, 1
        for e in (*ENTRIES, *SYSTEM_6[::3], *SYSTEM_7[::7]):
            yield e.code + ' R', regenerative(e.term), 2

    def test_every_centre_and_relation_is_there(self):
        for name, term, lead in self.every():
            seen = words_in(figure(term, lead))
            for c in centres(term):
                self.assertEqual(seen.count(str(c.n)), 2, f'{name}: centre {c.n} once in each view')
            for r in analyse(term, lead).relations:
                if r.kind != 'identity':
                    self.assertIn(r.label, seen, name)
            for labels, _, _ in Words(term, lead).relations() if len(list(centres(term))) in NAMES else ():
                self.assertLessEqual(set(labels.split(', ')), set(seen), f'{name}: the text has what the drawing does not')
            self.assertEqual(len(drawn(term, lead).d.images), len(analyse(term, lead).images), f'{name}: virtual images')

    def test_letters_have_room(self):
        """No letter is on another, and no L or D is on a line."""
        for name, term, lead in self.every():
            scene = drawn(term, lead)
            words = scene.d.words
            for i, a in enumerate(words):
                for b in words[i + 1:]:
                    self.assertFalse(min(a[2], b[2]) - max(a[0], b[0]) > 4 and min(a[3], b[3]) - max(a[1], b[1]) > 4, f'{name}: {a[4]} is on {b[4]}')
                if a[4][0] in 'LD':
                    self.assertFalse(any(a[0] + 6 < x < a[2] - 6 and a[1] + 5 < y < a[3] - 5 for x, y in scene.tracks), f'{name}: {a[4]} is on a line')

    def test_one_size(self):
        """An interface is one block, an opening one opening, however they are turned."""
        for name, term, lead in self.every():
            for kind, deep, long in blocks(figure(term, lead)):
                self.assertEqual((deep, long), {'plate': (130, 260), 'opening': (54, 148), 'ring': (126, 214)}[kind], name)

    def test_one_scale(self):
        for e in (ENTRIES[0], SYSTEM_6[10], SYSTEM_7[60]):
            svg = td.figure(e.term)
            wide, high, w, h = map(float, re.search(r'width="([\d.]+)" height="([\d.]+)" viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
            self.assertAlmostEqual(wide / w, td.SCALE, 3)
            self.assertAlmostEqual(high / h, td.SCALE, 3)

    def test_every_line_goes_where_its_relation_says(self):
        """Follows each line as drawn. Every piece leads on along the path, and together they pass every centre on it."""
        for name, term, lead in self.every():
            scene = drawn(term, lead)
            at = shapes(scene)
            for ln, pieces in scene.course.items():
                path = ln.out + ln.into
                if len(path) == len(list(centres(term))) and not ln.into and all(not (len(c.inside) > 1) for c in centres(term)):
                    continue                                 # Universal Hierarchy is one straight line
                passed = set()
                for p, q in pieces:
                    a, b = ([i for i, k in enumerate(path) if te.within(x, at[k], 7)] for x in (p, q))
                    # A piece between two turns in a gap touches no block. It only joins the ones that do.
                    if a and b and a != b:
                        self.assertGreater(sum(b) / len(b), sum(a) / len(a), f'{name}: {ln.label} runs backwards')
                    passed.update(a, b)
                self.assertEqual(passed, set(range(len(path))), f'{name}: {ln.label} {path} misses a centre')
                for k in path:
                    if k in scene.home and ln in scene.home[k].lanes:
                        self.assertLessEqual(abs(scene.home[k].lanes[ln]), te.OPEN + 1, f'{name}: {ln.label} misses the opening of {k}')

    def test_nothing_runs_into_anything(self):
        for name, term, lead in self.every():
            scene = drawn(term, lead)
            self.assertEqual((scene.lost, scene.through_blocks), (0, 0), f'{name}: a line back finds no way round')
            at = list(shapes(scene).items())
            for i, (a, p) in enumerate(at):
                for b, q in at[i + 1:]:
                    if scene.home[a] is not scene.home[b]:
                        small = [[(x + (cx - x) * .04, y + (cy - y) * .04) for x, y in s] for s in (p, q)
                                 for cx, cy in [(sum(v[0] for v in s) / 4, sum(v[1] for v in s) / 4)]]
                        self.assertFalse(te.overlap(*small), f'{name}: {a} is on {b}')
            for i, p in enumerate(scene.tags):
                self.assertTrue(all(math.dist(p, q) > 56 for q in scene.tags[i + 1:]), f'{name}: two labels meet')

    def test_both_views_have_the_same_side_on_the_left(self):
        for name, term, lead in self.every():
            scene = drawn(term, lead)
            inner = term
            while len(inner) == 1 and inner[0].inside:
                inner = inner[0].inside
            if len(inner) == 2 and any(c.inside for c in inner):
                at = {k: sum(p[0] for p in s) for k, s in shapes(scene).items()}
                down = not (scene.walls and scene.walls.frame.turn == 0)
                first = {c.n: d.x for c, d in ((c, d) for c in inner for d in td.settle(inner, False)[1] if d.label == str(c.n))}
                if down:
                    a, b = inner[0].n, inner[1].n
                    self.assertEqual(at[a] < at[b], first[a] < first[b], name)

    def test_innermost_circles_have_one_size(self):
        for name, term, _ in self.every():
            small = {e.get('rx') for e in ElementTree.fromstring(f'<svg xmlns="{SVG[1:-1]}">{td.passive(term).body()}</svg>').iter(SVG + 'ellipse')}
            self.assertIn(td.n(td.INNER * td.SLIM * td.LARGE), small, name)
            self.assertEqual(min(small, key=float), td.n(td.INNER * td.SLIM * td.LARGE), name)

    def test_saved_figures_are_current(self):
        for system, entries, name in self.saved:
            folder = os.path.join(HERE, '..', 'docs', 'figures', system)
            self.figures_there(folder, entries)
            for e in entries:
                with open(os.path.join(folder, f'{e.code}.svg'), encoding='utf-8') as f:
                    self.assertEqual(f.read(), td.figure(e.term, f'{e.code} {name(e)}', act=drawn(e.term, 1).d), e.code)

    def figures_there(self, folder, entries):
        self.assertEqual(sorted(os.listdir(folder)), sorted(f'{e.code}.svg' for e in entries))

    def test_ids_used_are_defined(self):
        svg = td.figure(ENTRIES[0].term)
        used = set(re.findall(r'url\(#(\w+)\)', ''.join(figure(e.term) for e in (*ENTRIES, *SYSTEM_6))))
        self.assertLessEqual(used, set(re.findall(r'id="(\w+)"', svg)))


if __name__ == '__main__':
    unittest.main()
