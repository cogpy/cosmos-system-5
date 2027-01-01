"""python -m unittest torch_nnn.test_crossings"""

import json
import re
import shutil
import subprocess
import unittest
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path

from .crossings import arrangements, depth, doors, one_pair, pairs, walls
from .crossings_page import page
from .faces import TERMS
from .flips import flips, terms
from .interfaces import matula
from .polygraph import called, grow, size, spaces

DOCS = Path(__file__).resolve().parent.parent / 'docs'


def together(points, lines) -> bool:
    """Whether the lines join all the points into one piece."""
    near = {p: set() for p in points}
    for a, b in lines:
        near[a].add(b)
        near[b].add(a)
    seen, new = set(), [min(points)]
    while new:
        here = new.pop()
        if here not in seen:
            seen.add(here)
            new += near[here]
    return seen == set(points)


class TestWalls(unittest.TestCase):
    def test_what_grows_from_a_term_is_joined_up_like_the_term(self):
        """The growths of a term are its spaces, and the walls join them into a tree."""
        for n in range(1, 10):
            for m in terms(n):
                self.assertEqual(spaces(m) - len(walls(m)), 1)
                self.assertEqual(sum(walls(m).values()), n)
                self.assertEqual({x for pair in walls(m) for x in pair}, set(grow(m)))
                self.assertTrue(together(grow(m), walls(m)))

    def test_every_wall_is_a_door_of_its_own(self):
        """Two different terms, and no other wall of any term leads between the same two."""
        for n, many in zip(range(1, 10), (1, 3, 9, 26, 75, 214, 612, 1747, 4995)):      # A000243
            found = [pair for m in terms(n) for pair in walls(m)]
            self.assertEqual((len(found), len({frozenset(pair) for pair in found})), (many, many))

    def test_a_door_nests_one_more_pair(self):
        for n in range(1, 10):
            for m in terms(n):
                self.assertTrue(all(depth(b) == depth(a) + 1 for a, b in walls(m)))
        self.assertEqual({called(m).code: depth(m) for m in terms(4)}, {'T1': 0, 'T2': 1, 'T3': 2, 'T4': 2, 'T5': 3, 'T6': 3, 'T8': 4, 'T7': 5, 'T9': 6})

    def test_every_term_can_be_reached(self):
        for n in range(1, 10):
            self.assertTrue(together(terms(n + 1), [pair for m in terms(n) for pair in walls(m)]))


class TestDoors(unittest.TestCase):
    def test_system_4(self):
        found = {code: {(called(x).code, goes_in) for x, goes_in in doors(matula(TERMS[code][0]))} for code in (f'T{k}' for k in range(1, 10))}
        self.assertEqual(found, {
            'T1': {('T2', True)}, 'T2': {('T1', False), ('T3', True), ('T4', True)}, 'T3': {('T2', False)},
            'T4': {('T2', False), ('T5', True), ('T6', True)}, 'T5': {('T4', False), ('T8', True)}, 'T6': {('T4', False), ('T8', True)},
            'T8': {('T5', False), ('T6', False), ('T7', True)}, 'T7': {('T8', False), ('T9', True)}, 'T9': {('T7', False)}})

    def test_they_are_the_walls_seen_from_each_side(self):
        for n in range(2, 9):
            found = {pair for m in terms(n - 1) for pair in walls(m)}
            self.assertEqual({(m, x) for m in terms(n) for x, goes_in in doors(m) if goes_in}, found)
            self.assertEqual({(x, m) for m in terms(n) for x, goes_in in doors(m) if not goes_in}, found)


class TestPairs(unittest.TestCase):
    def test_campbells_nine(self):
        """What two centres that face each other hold settles how many ways one can go into the other."""
        found = {code: [(p.members, p.ways) for p in pairs(TERMS[code][0])] for code in (f'T{k}' for k in range(1, 10))}
        self.assertEqual(found, {
            'T1': [((1, 2), 2), ((3, 4), 2)], 'T2': [], 'T3': [((2, 3), 0)], 'T4': [((1, 2), 2), ((3, 4), 1)], 'T5': [((3, 4), 1)],
            'T6': [], 'T7': [((3, 4), 2)], 'T8': [((1, 3), 1)], 'T9': []})

    def test_his_words(self):
        said = {code: [p.called for p in pairs(TERMS[code][0])] for code in ('T1', 'T3', 'T4')}
        self.assertEqual(said, {'T1': ['coalesced', 'coalesced'], 'T3': ['partly coalesced'], 'T4': ['coalesced', 'facing']})

    def test_the_words_go_with_the_ways_in_every_system(self):
        words = {2: 'coalesced', 1: 'facing', 0: 'partly coalesced'}
        for n in range(2, 11):
            for m in terms(n):
                for p in pairs(called(m).term):
                    self.assertEqual(p.called, words[p.ways], called(m).code)

    def test_a_way_in_is_a_door(self):
        for n in range(2, 9):
            for m in terms(n):
                inward = {x for x, goes_in in doors(m) if goes_in}
                for p in pairs(called(m).term):
                    self.assertEqual(len(p.leads), min(p.ways, 1), called(m).code)     # both ways in give the same shape
                    self.assertTrue(set(p.leads) <= inward)


# --- every arrangement one by one, with no formula --------------------------------------------

@lru_cache(None)
def single(n: int, most: int):
    """One circle round anything, or two that cross, with anything in the two sides and in what they share."""
    found = [('o', x) for x in listed(n - 1, most)]
    if most > 1 and n > 1:
        for a in range(n - 1):
            for b in range(n - 1 - a):
                for left, right, shared in product(listed(a, most), listed(b, most), listed(n - 2 - a - b, most)):
                    if left <= right:
                        found.append(('x', left, right, shared))
    return sorted(set(found))


@lru_cache(None)
def listed(n: int, most: int):
    if n == 0:
        return [()]
    return sorted({tuple(sorted((*rest, piece))) for k in range(1, n + 1) for piece in single(k, most) for rest in listed(n - k, most)})


def crossing(a) -> list:
    return [p for piece in a for p in ([piece] if piece[0] == 'x' else []) + [q for part in piece[1:] for q in crossing(part)]]


class TestCounts(unittest.TestCase):
    """The numbers are R. J. Mathar's, arXiv:1603.00077, except for the last row from five on. See the page."""

    def test_known(self):
        self.assertEqual([arrangements(n, 1) for n in range(1, 11)], [len(terms(n)) for n in range(1, 11)])
        self.assertEqual([one_pair(n) for n in range(1, 11)], [0, 1, 4, 15, 50, 162, 506, 1558, 4727, 14227])
        self.assertEqual([arrangements(n, 2) for n in range(1, 11)], [1, 3, 8, 27, 90, 330, 1225, 4729, 18554, 74234])
        self.assertEqual([arrangements(n, 3) for n in range(1, 8)], [1, 3, 14, 61, 296, 1561, 8479])

    def test_listing(self):
        for n in range(1, 7):
            self.assertEqual(arrangements(n, 2), len(listed(n, 2)))
            self.assertEqual(one_pair(n), sum(len(crossing(a)) == 1 for a in listed(n, 2)))

    def test_doors_are_pairs_with_an_empty_circle(self):
        """One circle has nothing in it, so its side and what the two share are empty."""
        for n in range(2, 7):
            ones = [crossing(a)[0] for a in listed(n, 2) if len(crossing(a)) == 1]
            self.assertEqual(sum(not shared and not (left and right) for _, left, right, shared in ones), sum(len(walls(m)) for m in terms(n - 1)))
            self.assertEqual(any(left and right and shared for _, left, right, shared in ones), n >= 5)


class TestPages(unittest.TestCase):
    def test_page_is_current(self):
        self.assertEqual(page(), (DOCS / 'CROSSINGS.md').read_text(encoding='utf-8'))

    @unittest.skipUnless(shutil.which('node'), 'needs node')
    def test_the_drawn_page_finds_the_same_walls_and_flips(self):
        """Runs the polygraph page's own functions on every term."""
        html = (DOCS / 'polygraph' / 'index.html').read_text(encoding='utf-8')
        code = ''.join(re.search(rf'const {f} = .*?\n(?=\S)', html, re.S)[0] for f in ('primes', 'index', 'inside', 'flip', 'walls'))
        every = [m for n in range(1, 11) for m in terms(n)]
        said = subprocess.run(['node', '-e', code + """
            console.log(JSON.stringify(JSON.parse(require('fs').readFileSync(0, 'utf8')).map((m, i) => [i < 1204 ? walls(m) : [], [...new Set(inside(m))].map(k => flip(m, k))])))"""],
                              input=json.dumps(every), capture_output=True, text=True, check=True).stdout
        self.assertEqual(sum(len(terms(n)) for n in range(1, 10)), 1204)       # the last System has no walls that lead on
        for m, (found, turned) in zip(every, json.loads(said)):
            self.assertEqual(Counter(map(tuple, found)), Counter(list(walls(m)) if size(m) < 11 else []), called(m).code)
            self.assertEqual(sorted(turned, key=str), sorted(flips(m).values(), key=str), called(m).code)


if __name__ == '__main__':
    unittest.main()
