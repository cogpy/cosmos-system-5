"""
Names from the myths of the world axis for the terms, one for each shape.

    python3 -m torch_nnn.archetypes                      # the layers, and how many terms are in each
    python3 -m torch_nnn.archetypes 9T4-2-4-3-2-4        # the name of a term, its head, and what it heads
    python3 -m torch_nnn.archetypes Three Crescents      # the term with a name, or those whose names hold the words
    python3 -m torch_nnn.archetypes --page               # docs/ARCHETYPES.md and docs/archetypes/

A term is read as in world_axis: the ground is what is outside everything, and up is inward. So an
outermost centre is something that stands on the ground, and the name says what stands there.

Particular      Nothing holds all the rest. Several things stand side by side, and each gets its own image.
Universal       One centre holds all the rest, and perhaps another inside it does too. That is a mountain
                under everything, with a step for each, and the name is that of what stands on top.

The names are this project's. The images come from motifs that M. A. van der Sluijs has numbered.
"""

import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

from .faces import CODES
from .interfaces import matula
from .system9_terms import ENTRIES
from .world_axis import branches, every

NUMBER = ('', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten')


class Word(NamedTuple):
    said: str                   # the word as it is said, and its other forms
    shape: str
    motifs: str                 # the motifs it comes from, by number


# What something with this many tips is called.
TIPS = {2: 'Crescent', 3: 'Trident', 4: 'Cross', 5: 'Hand', 6: 'Wheel', 7: 'Lampstand', 8: 'Lotus', 9: 'Sunburst'}
RAISED = {0: '', 1: 'Raised ', 2: 'Twice-Raised ', 3: 'Thrice-Raised '}

WORDS: List[Word] = [
    Word('Seed Seeds', 'a centre with nothing in it, standing by itself', '95'),
    Word('Pillar Pillars', 'a centre with one in it', '53'),
    Word('Ladder Ladders', 'three or more, each in the next: Ladder of Three, of Four, …', '188'),
    Word('Crescent Crescents', 'a centre that holds two', '249'),
    Word('Trident Tridents', 'a centre that holds three', '257'),
    Word('Cross Crosses', 'a centre that holds four', '224, 250'),
    Word('Hand Hands', 'a centre that holds five', ''),
    Word('Wheel Wheels', 'a centre that holds six', '92'),
    Word('Lampstand', 'a centre that holds seven', ''),
    Word('Lotus', 'a centre that holds eight', ''),
    Word('Sunburst', 'a centre that holds nine', ''),
    Word('Raised Twice-Raised Thrice-Raised Four-Times-Raised Five-Times-Raised Six-Times-Raised', 'one or more centres round it, like a stem', ''),
    Word('Bearing Bear Bears That Each', 'has these on its tips. A tip that is not mentioned has an empty centre', ''),
    Word('Beside', 'on the same ground', ''),
    Word('Mountain Step Steps', 'one or more centres round everything', '96, 194'),
    Word(' '.join(NUMBER) + ' a and of on', '', ''),
]

# A term held by this many centres is in this layer. From five on they are the nine families.
LAYERS = ['patterns', 'groupings', 'phases', 'categories', 'divisions', 'families', 'families', 'families', 'families', 'families']


# --- the name of a term -------------------------------------------------------------------------

@lru_cache(None)
def steps(m: int) -> Tuple[int, int]:
    """How many centres hold everything, and what is inside the last of them."""
    k = 0
    while len(branches(m)) == 1:
        m, k = branches(m)[0], k + 1
    return k, m


def _list(said: Sequence[str]) -> str:
    return ' and '.join([', '.join(said[:-1]), said[-1]]) if len(said) > 1 else said[0]


def _tallied(held: Sequence[int]) -> List[Tuple[int, int]]:
    """What is held and how many times, the largest first."""
    return sorted(Counter(held).items(), key=lambda x: (-len(every(x[0])), x[0]))


def _bears(inside: int) -> List[int]:
    """What is on the tips of a figure, leaving out empty centres."""
    return [b for b in branches(steps(inside)[1]) if b > 1]


def _figure(inside: int, times: int, article: bool, verbs: Tuple[str, str]) -> str:
    """One thing that stands on the ground or on a tip, or several that are alike. inside is what its lowest centre holds."""
    stem, top = steps(inside)
    many = times > 1
    if top == 1:                                    # a single line of centres
        word, size = ('Seed', '') if stem == 0 else ('Pillar', '') if stem == 1 else ('Ladder', f' of {NUMBER[stem + 1]}')
        said = word + 's' * many + size
    else:
        word = TIPS[len(branches(top))]
        said = RAISED.get(stem, f'{NUMBER[stem]}-Times-Raised ') + word + ('es' if word[-1] == 's' else 's') * many
    said = f'{NUMBER[times]} {said}' if many else f'a {said}' if article else said
    held = _tallied(_bears(inside))
    if held:
        # what bears something itself comes last, so that it is plain who bears what
        held.sort(key=lambda x: bool(_bears(x[0])))
        said += f' {verbs[many]} ' + _list([_figure(b, n, True, ('That Bears', 'That Each Bear')) for b, n in held])
    return said


@lru_cache(None)
def name(m: int) -> str:
    """The name of a term, from its Matula number."""
    k, top = steps(m)
    if top == 1:                                    # one centre in another to the end: the axis and nothing else
        return _figure(branches(m)[0], 1, False, ('', ''))
    things = _tallied(branches(top))
    bearing = [x for x in things if _bears(x[0])]
    plain = [x for x in things if not _bears(x[0])]
    said = [_figure(b, n, i > 0, ('Bearing', 'Each Bearing')) for i, (b, n) in enumerate(bearing)]
    if plain:
        said.append(_list([_figure(b, n, bool(said) or i > 0, ('', '')) for i, (b, n) in enumerate(plain)]))
    return ', Beside '.join(said) + (', on a Mountain' if k else '') + (f' of {NUMBER[k]} Steps' if k > 1 else '')


# --- what heads what ----------------------------------------------------------------------------

def head(code: str) -> Optional[str]:
    """
    The universal term over a term: the last number that is not 1 becomes 1.

    A number says where a centre is put, and 1 is round everything. So the head has the same centres
    up to that one, which now holds all the others. The codes with only 1s are the nine families.
    """
    parts = code.split('-')
    last = max((i for i in range(1, len(parts)) if parts[i] != '1'), default=0)
    return '-'.join(parts[:last] + ['1'] * (len(parts) - last)) if last else None


@lru_cache(None)
def patterns() -> Dict[str, List[str]]:
    """The particular terms of System 9 under each universal term."""
    under = defaultdict(list)
    for e in ENTRIES:
        if steps(matula(e.term))[0] == 0:
            under[head(e.code)].append(e.code)
    return dict(under)


def main() -> None:
    args = sys.argv[1:]
    if args == ['--page']:
        from .archetypes_page import pages
        docs = Path(__file__).resolve().parent.parent / 'docs'
        for path, text in pages().items():
            (docs / path).parent.mkdir(exist_ok=True)
            (docs / path).write_text(text, encoding='utf-8')
            print(path)
        return
    nine = {e.code: matula(e.term) for e in ENTRIES}
    if not args:
        found = Counter(steps(m)[0] for m in nine.values())
        for k, n in sorted(found.items()):
            print(f'{k} centres round everything: {n:3} ({LAYERS[k]})')
        return
    numbers = {code: m for m, code in CODES.items()}
    words = ' '.join(args)
    if words in numbers:
        m = numbers[words]
        print(f'{words}: {name(m)}')
        if words in nine and head(words):
            print(f'  under {head(words)}: {name(nine[head(words)])}')
        for code in patterns().get(words, []):
            print(f'  over {code}: {name(nine[code])}')
        return
    exact = [code for code, m in numbers.items() if name(m).lower() == words.lower()]
    found = exact or [code for code, m in nine.items() if words.lower() in name(m).lower()]
    if not found:
        sys.exit(f'{words} is not a code, and no name of System 9 has these words')
    for code in found:
        print(f'{code}: {name(numbers[code])}')


if __name__ == '__main__':
    main()
