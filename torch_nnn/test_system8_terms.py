"""python -m unittest torch_nnn.test_system8_terms"""

import unittest
from collections import Counter
from pathlib import Path

from .algebra import kind
from .faces import CODES, below, define, held
from .flips import flips, terms
from .interfaces import NAMES, Words, analyse, centres, groups, matula, write
from .system6_terms import ENTRIES as SYSTEM_6
from .system7_terms import ENTRIES as SYSTEM_7
from .system7_terms import TERMS_7, carry_on
from .system8_page import depth, pages
from .system8_terms import ENTRIES, TERMS_8, title

ROOT = Path(__file__).resolve().parent.parent


class TestRule(unittest.TestCase):
    def test_every_nesting_of_eight_once(self):
        self.assertEqual(sorted(matula(e.term) for e in ENTRIES), sorted(terms(8)))
        self.assertEqual((len(ENTRIES), len(TERMS_8)), (286, 286))
        self.assertEqual(Counter(kind(matula(e.term)) for e in ENTRIES), {'closed': 115, 'open': 115, 'bridge': 56})

    def test_the_two_new_places_change_nothing_in_system_7(self):
        before = [(e.code, e.term) for e in SYSTEM_6]
        self.assertEqual(carry_on(before, elsewhere=True), carry_on(before))

    def test_the_code_is_the_system_7_term_left_without_form(self):
        for e in ENTRIES:
            self.assertEqual(sorted(c.n for c in centres(e.term)), [1, 2, 3, 4, 5, 6, 7, 8])
            self.assertEqual({n: f - {8} for n, f in held(e.term).items() if n != 8}, held(TERMS_7[e.before].term), e.code)
            self.assertEqual(e.code, f'8{e.before[1:]}-{e.where}')

    def test_the_last_number_is_where_form_is(self):
        for e in ENTRIES:
            faces = held(e.term)
            around = [n for n in faces if n != 8 and 8 in faces[n]]
            with_routines = any({7, 8} <= f for f in faces.values())
            if e.where == 1:
                self.assertEqual([c.n for c in e.term], [8])
            elif e.where == 3:
                self.assertEqual(around, [])
            else:
                holder = min(around, key=lambda n: len(faces[n]))
                beside = [n for n in faces[holder] if n not in (holder, 8)]
                self.assertEqual(with_routines, e.where in (2, 4), e.code)
                self.assertEqual(holder == 7, e.where == 2, e.code)
                self.assertEqual(bool(beside), e.where in (4, 6), e.code)
        self.assertEqual(Counter(e.where for e in ENTRIES), {1: 115, 2: 55, 3: 98, 4: 14, 5: 2, 6: 2})


class TestTable(unittest.TestCase):
    def test_system_7_terms_on_the_faces_tell_them_apart(self):
        faces = [below(matula(e.term)) for e in ENTRIES]
        self.assertEqual({sum(k for _, k in f) for f in faces}, {8})
        self.assertEqual(len({frozenset(m for m, _ in f) for f in faces}), 286)
        self.assertTrue(all(CODES[m] in TERMS_7 for f in faces for m, _ in f))

    def test_flips_stay_in_system_8(self):
        self.assertTrue(all(CODES[m] in TERMS_8 for e in ENTRIES for m in flips(matula(e.term)).values()))

    def test_definitions(self):
        self.assertEqual(len({define(e.term) for e in ENTRIES}), 286)
        self.assertIn('Routines holds the heptametron it makes with', define(TERMS_8['8T9-1-1-1-1'].term))

    def test_virtual_divides_into_civic_and_role(self):
        self.assertEqual(NAMES[8], {1: NAMES[7][1], 2: 'Civic Knowledge', 3: 'Role Knowledge', **{n + 1: NAMES[7][n] for n in range(3, 8)}})
        self.assertEqual(NAMES[7][2], 'Virtual Knowledge')

    def test_every_term_has_a_name_of_its_own(self):
        self.assertEqual(len({title(e) for e in ENTRIES}), 286)
        self.assertEqual(title(TERMS_8['8T4-2-2-1-1']), 'Organized Input, Drawing on the Senses, Drawing on Emotion, Held in Routines, Within the Body')
        self.assertEqual([title(e).split(', ')[-1] for e in ENTRIES if e.where > 4],
                         ['Idea Filled by Form', 'Senses Filled by Form', 'Idea and Form Side by Side', 'Idea and Form Side by Side'])

    def test_depth(self):
        """Against a count that builds no trees: forests no deeper than h are multisets of trees one less deep."""
        upto = [[1] + [0] * 8]
        for _ in range(8):
            ways = [1] + [0] * 8
            for k in range(1, 9):
                for _ in range(upto[-1][k - 1]):
                    for i in range(k, 9):
                        ways[i] += ways[i - k]
            upto.append(ways)
        found = Counter(depth(e.term) for e in ENTRIES)
        self.assertEqual([found[h] for h in range(1, 9)], [b[8] - a[8] for a, b in zip(upto, upto[1:])])
        self.assertEqual(found[1] + found[2], 22)

    def test_eight_in_one_space(self):
        alone = [e for e in ENTRIES if len(e.term) == 8]
        self.assertEqual([e.code for e in alone], ['8T1-3-3-3-3'])
        term = alone[0].term
        self.assertEqual([[c.n for c in g] for g in groups(term)], [[1, 2], [3, 4, 5], [6, 7, 8]])
        self.assertEqual(analyse(term).images, ((3, 4), (3, 5), (4, 5)))
        self.assertIn('within each of Role Knowledge(3), Conceptual Knowledge(4) and Somatic Knowledge(5).', ' '.join(Words(term).notes()))

    def test_two_pairs_line_up_wherever_they_are(self):
        for e in ENTRIES:
            books = sum(len([g for g in groups(c) if len(g) == 2 and not any(x.inside for x in g)]) == 2 for c in (e.term, *(c.inside for c in centres(e.term))))
            self.assertEqual(' '.join(Words(e.term).arrangement()).count('Perceptual Axis'), books, write(e.term))

    def test_pages_are_current(self):
        found = pages()
        self.assertEqual({p.name for p in (ROOT / 'docs' / 'system8').iterdir()}, {f'T{k}.md' for k in range(1, 10)})
        self.assertEqual(sum(text.count('](../figures/system8/') for text in found.values()), len(ENTRIES))
        for name, text in found.items():
            self.assertEqual(text, (ROOT / 'docs' / name).read_text(encoding='utf-8'), name)
        self.assertEqual(len(SYSTEM_7), 115)


if __name__ == '__main__':
    unittest.main()
