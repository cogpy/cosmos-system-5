"""python -m unittest torch_nnn.test_atlas"""

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from .apl import title
from .apl_world import nine, seats
from .atlas import DOCS, build, data, every, files, rows
from .interfaces import matula, parse

PAGE = (DOCS / 'atlas' / 'index.html').read_text(encoding='utf-8')


class TestAtlas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.terms = every()
        cls.rows = rows(cls.terms)

    def test_every_term_of_seven_systems(self):
        self.assertEqual(Counter(t.system for t in self.terms), {4: 9, 5: 20, 6: 48, 7: 115, 8: 286, 9: 719, 10: 1842})
        self.assertEqual(len({t.code for t in self.terms}), 3039)
        self.assertEqual(len({matula(t.term) for t in self.terms}), 3039)
        self.assertEqual(len(re.findall('3,039', PAGE)), 2)

    def test_data_is_current(self):
        found = data()
        self.assertEqual({p.name for p in (DOCS / 'atlas' / 'text').iterdir()}, {f'{n}.js' for n in range(4, 11)})
        for name, text in found.items():
            self.assertTrue(text == (DOCS / 'atlas' / name).read_text(encoding='utf-8'), name)
        for n in range(4, 11):                               # one line for each term, in the same order
            self.assertEqual(found[f'text/{n}.js'].count('\n[') , sum(t.system == n for t in self.terms))

    def test_every_term_has_an_image_of_its_own(self):
        images = {r['c']: r['e'] for r in self.rows}
        self.assertEqual(len(set(images.values())), 3039)
        self.assertEqual([images[c] for c in ('T9', '9T4-2-4-3-2-4', '10T1-3-3-3-3-3-1')], ['Ladder of Four', 'Three Crescents', 'Nine Seeds, on a Mountain'])

    @unittest.skipUnless(shutil.which('node'), 'needs node')
    def test_an_image_is_found_by_its_words(self):
        """Runs the page's own match: as they were typed or in another order, with or without hyphens, and exact ones first."""
        lines = [re.search(rf'const {f} = .*?\n(?=\S)', PAGE, re.S)[0] for f in ('plain', 'spoken', 'pictured')]
        asked = ['three crescents', 'Crescent, a pillar', 'twice raised cross', 'pillar crescent mountain', 'rescent', 'emotion']
        said = subprocess.run(['node', '-e', ''.join(lines) + """
            const [asked, images] = JSON.parse(require('fs').readFileSync(0, 'utf8')), T = images.map(e => ({pic: spoken(e)}))
            console.log(JSON.stringify(asked.map(q => T.map(t => pictured(t, q)))))"""],
                              input=json.dumps([asked, [r['e'] for r in self.rows]]), capture_output=True, text=True, check=True).stdout
        found = {q: {r['e']: level for r, level in zip(self.rows, levels) if level} for q, levels in zip(asked, json.loads(said))}
        self.assertEqual([e for e, level in found['three crescents'].items() if level == 3], ['Three Crescents'])
        self.assertEqual(found['three crescents']['Three Crescents and a Seed'], 2)
        self.assertEqual(found['three crescents']['Two Crescents, on a Mountain of Three Steps'], 1)
        self.assertIn('Crescent, a Pillar and a Seed, on a Mountain', found['Crescent, a pillar'])
        self.assertTrue(found['twice raised cross'] and all('Twice-Raised' in e for e in found['twice raised cross']))
        self.assertIn('Crescent and a Pillar, on a Mountain', found['pillar crescent mountain'])
        self.assertEqual((found['rescent'], found['emotion']), ({}, {}))

    def test_every_pattern_of_alexander_is_at_its_term(self):
        found = {r['v'][0]: r for r in self.rows if 'v' in r}
        self.assertEqual(sorted(found), list(range(1, 254)))
        for p, r in found.items():
            self.assertEqual(r['m'], seats()[p])
            self.assertEqual(matula(parse(r['v'][1])), r['m'], 'its nine nest as the term does')
            self.assertEqual(sorted(map(int, re.findall(r'\d+', r['v'][1]))), list(nine(p)))
        titles = json.loads(re.search(r'window\.PATTERNS = (\[.*?\])\n', data()['terms.js'], re.S)[1])
        self.assertEqual((len(titles), titles[126]), (253, 'Intimacy gradient'))

    @unittest.skipUnless(shutil.which('node'), 'needs node')
    def test_a_pattern_is_found_by_title_or_number(self):
        lines = [re.search(rf'const {f} = .*?\n(?=\S)', PAGE, re.S)[0] for f in ('plain', 'spoken', 'titled')]
        lines.append(re.search(r'const branches = .*?\n\}\n', PAGE, re.S)[0])
        asked = ['intimacy gradient', 'Gradient', 'pattern 127', 'patterns', 'pattern', 'light on two sides', 'adient', 'pattern 300', 'sides light']
        said = subprocess.run(['node', '-e', ''.join(lines) + """
            const [asked, titles] = JSON.parse(require('fs').readFileSync(0, 'utf8')), T = titles.map((s, i) => ({v: [i + 1], own: spoken(s)}))
            console.log(JSON.stringify([asked.map(q => T.filter(t => titled(t, q)).map(t => t.v[0])), branches('((3)(20)1)(4)'), titled({}, 'pattern')]))"""],
                              input=json.dumps([asked, [title(p) for p in range(1, 254)]]), capture_output=True, text=True, check=True).stdout
        found, tree, none = json.loads(said)
        everyone = list(range(1, 254))
        self.assertEqual(found, [[127], [127], [127], everyone, everyone, [159], [], [], []])
        self.assertEqual(tree, [[1, [[3, []], [20, []]]], [4, []]])
        self.assertFalse(none)

    def test_steps_lead_back(self):
        """A flip can be undone, and every face is a term one centre smaller, one for each centre."""
        for i, r in enumerate(self.rows):
            for j in r['u']:
                self.assertIn(i, self.rows[j]['u'], r['c'])
                self.assertEqual(self.rows[j]['s'], r['s'])
            self.assertEqual(sum(k for _, k in r['b']), r['s'] if r['s'] > 4 else 0, r['c'])
            self.assertTrue(all(self.rows[j]['s'] == r['s'] - 1 for j, _ in r['b']), r['c'])
            if 'p' in r:
                self.assertIn(r['p'][0], [j for j, _ in r['b']], f"{r['c']}: what it is made from is on a face of it")

    def test_circles(self):
        for r in self.rows:
            self.assertEqual(len(r['d']), 3 * r['s'], r['c'])
            for x, y, size in zip(*[iter(r['d'])] * 3):
                self.assertLess((x * x + y * y) ** .5 + size, 101, r['c'])

    def test_every_drawing_is_there(self):
        for t in self.terms:
            self.assertTrue((DOCS / 'figures' / f'system{t.system}' / f'{t.code}.svg').is_file(), t.code)

    def test_page_needs_nothing_from_elsewhere(self):
        self.assertEqual(re.findall(r'(?:src|href)="(?:https?:)?//', PAGE), [])

    def test_website(self):
        where = files(self.terms)
        self.assertLessEqual(max(Counter(where.values()).values()), 30)
        with tempfile.TemporaryDirectory() as folder:
            build(Path(folder))
            found = {}
            for f in (Path(folder) / 'drawings').iterdir():
                found.update({code: f.stem for code in json.loads(f.read_text(encoding='utf-8'))})
            self.assertEqual(found, where)
            self.assertIn('"g":"9T4-2"', (Path(folder) / 'terms.js').read_text(encoding='utf-8'))

    @unittest.skipUnless(shutil.which('node'), 'needs node')
    def test_a_nesting_is_found_in_any_order(self):
        """Runs the page's own function on every nesting, turned round and without its numbers."""
        shape = re.search(r'const shape = text => \{.*?\n\}\n', PAGE, re.S)[0]
        said = subprocess.run(['node', '-e', shape + '''
            const turn = s => [...s].reverse().map(c => c === '(' ? ')' : c === ')' ? '(' : '').join('')
            const all = JSON.parse(require('fs').readFileSync(0, 'utf8'))
            console.log(JSON.stringify([new Set(all.map(shape)).size, all.every(t => shape(t) === shape(turn(t))), shape('(()'), shape('())(')]))'''],
                              input=json.dumps([r['t'] for r in self.rows]), capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(said), [3039, True, None, None])


if __name__ == '__main__':
    unittest.main()
