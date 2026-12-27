"""python -m unittest torch_nnn.test_system8_diagrams"""

import unittest

from . import test_term_diagrams as drawings
from .interfaces import regenerative
from .system7_terms import title
from .system8_terms import ENTRIES


class TestSystem8(drawings.TestDrawings):
    """The checks of test_term_diagrams on every term of System 8."""

    saved = (('system8', ENTRIES, title),)

    def every(self):
        for e in ENTRIES:
            yield e.code, e.term, 1
        for e in ENTRIES[::13]:
            yield e.code + ' R', regenerative(e.term), 2


if __name__ == '__main__':
    unittest.main()
