"""
python -m unittest torch_nnn.test_system10_diagrams

There are 1,842 drawings to check, so this is in six parts that can run side by side:

    python -m unittest torch_nnn.test_system10_diagrams.TestClosedClosed     # and the other five
"""

import unittest

from . import test_system9_diagrams as nine
from .system10_terms import ENTRIES, part


class System10(nine.Part):
    system, every_term = 'system10', ENTRIES
    part = staticmethod(part)


class TestClosedClosed(System10):
    which = 'closed-closed'


class TestClosedOpen(System10):
    which = 'closed-open'


class TestOpenClosed(System10):
    which = 'open-closed'


class TestOpenOpen(System10):
    which = 'open-open'


class TestRoundOrBesideABridge(System10):
    which = 'closed-bridge open-bridge'


class TestBridges(System10):
    which = 'bridge'


if __name__ == '__main__':
    unittest.main()
