"""
python -m unittest torch_nnn.test_system9_diagrams

There are 719 drawings to check, so this is in three parts that can run side by side:

    python -m unittest torch_nnn.test_system9_diagrams.TestClosed     # and TestOpen, TestBridges
"""

import os
import unittest

from . import test_term_diagrams as drawings
from .algebra import kind
from .interfaces import matula, regenerative
from .system7_terms import title
from .system9_terms import ENTRIES


class System9(drawings.TestDrawings):
    """The checks of test_term_diagrams on every System 9 term of one kind."""

    which = ''

    @classmethod
    def setUpClass(cls):
        if not cls.which:
            raise unittest.SkipTest('this is what the three parts share')
        cls.entries = [e for e in ENTRIES if kind(matula(e.term)) == cls.which]
        cls.saved = (('system9', cls.entries, title),)

    @classmethod
    def tearDownClass(cls):
        drawings.drawn.cache_clear()
        drawings.figure.cache_clear()

    def every(self):
        for e in self.entries:
            yield e.code, e.term, 1
        for e in self.entries[::19]:
            yield e.code + ' R', regenerative(e.term), 2

    def figures_there(self, folder, entries):
        """Its share of the folder. TestClosed looks for what does not belong."""
        there = sorted(os.listdir(folder))
        self.assertLessEqual({f'{e.code}.svg' for e in entries}, set(there))
        if self.which == 'closed':
            self.assertEqual(there, sorted(f'{e.code}.svg' for e in ENTRIES))


class TestClosed(System9):
    which = 'closed'


class TestOpen(System9):
    which = 'open'


class TestBridges(System9):
    which = 'bridge'


if __name__ == '__main__':
    unittest.main()
