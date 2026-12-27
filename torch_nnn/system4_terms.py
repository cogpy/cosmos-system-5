"""The nine terms of System 4 in the form the larger Systems have. They are Campbell's own: see system5_terms."""

from typing import List, NamedTuple

from .interfaces import Term, parse
from .system5_terms import FUNCTION, SYSTEM_4


class Entry(NamedTuple):
    code: str
    function: int
    name: str
    term: Term


ENTRIES: List[Entry] = [Entry(f'T{k}', k, FUNCTION[k], parse(SYSTEM_4[k])) for k in range(9, 0, -1)]
