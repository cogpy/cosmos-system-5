"""Writes docs/SYSTEM7_TERMS.md. Use python3 -m torch_nnn.system7_terms --page."""

from collections import Counter

from .algebra import kind
from .faces import CODES, LETTERS, define, signature, smaller, ties
from .flips import flips, terms
from .interfaces import NAMES, matula, write
from .system7_terms import ENTRIES, PLACE, carry_on

INTRO = '''# The 115 terms of System 7

Every way of nesting seven centres, each with a code, a definition by [the faces of the simplex](FACES.md), the System 6 terms it is made from, and the terms one [flip](FLIPS.md) away.

**What is certain and what is not.** The list is certain: <<TOTAL>> nestings, of which <<KINDS>>. So are the faces and the flips, which need only the nesting. The numbers on the centres are carried on from System 6, and with them the codes and the words. In the sources used here Campbell draws no term of either.

**What is left out.** There are no R relations, P projections or drawings for System 7. Those need a rule for how seven centres face each other in one space, and there is nothing yet to choose one by.

## The centres

<<CENTRES>>

At each step so far the new kind of knowledge has come in just before Routines: Emotional in System 5, Somatic in System 6. System 7 puts one more in the same place, so centres 1 to 4 keep their names.

**"<<VIRTUAL>>" is a placeholder.** It stands for playing a part through an avatar, as in a game. Nothing but the wording depends on it. To change it, change `NAMES[7]` in `torch_nnn/interfaces.py` and write this page again.

## The codes

A code is the System 6 term that is left when Form(7) is taken away, with one more number for where (7) is.

<<PLACES>>

This is the rule of [System 6](SYSTEM6_TERMS.md) with nothing added, and it reaches every term. **System 8 is where it runs out:** there it reaches <<EIGHT>>. The four it misses are the four pairs, 2+2+2+2, and three of those that split 4+4.

A family has the name of the System 4 term its code begins with. It is not a name for the single term, so the definitions do that work here.

## Seven smaller terms on the faces

Rub out any one centre of a System 7 term and a System 6 term is left on the opposite face. There are seven such faces. No two of the 115 terms have the same System 6 terms on them, even without counting how often each appears. The one opposite Form(7) is always the term the code begins with.

Counting vertices, edges and faces is not enough to tell the terms apart: <<TIES>>

## The table

The Matula number is the number of the tree, the same one the services, the atoms and other lists of these trees use. The columns v to m count the centres that hold a vertex, an edge, a face and so on, up to the whole.

<<TABLE>>

## What each centre holds

<<DEFINITIONS>>

## Writing it again

```bash
python3 -m torch_nnn.system7_terms --page
python3 -m torch_nnn.system7_terms 7T4-2-2-1    # one term
```
'''


def centre_names() -> str:
    out = ['| Centre | System 5 | System 6 | System 7 |', '|---:|---|---|---|']
    return '\n'.join(out + [f"| {n} | {NAMES[5].get(n, '')} | {NAMES[6].get(n, '')} | {NAMES[7][n]} |" for n in NAMES[7]])


def places() -> str:
    count = Counter(e.where for e in ENTRIES)
    return '\n'.join(['| Last number | Form(7) is | Terms |', '|---|---|---:|'] + [f'| {k} | {text} | {count[k]} |' for k, text in PLACE.items()])


def table() -> str:
    letters = ' | '.join(LETTERS)
    out = [f'| Code | Family | Nesting | Kind | Matula | {letters} | System 6 terms on its faces | One flip away |',
           '|---|---|---|---|---:|' + '---:|' * len(LETTERS) + '---|---|']
    for e in ENTRIES:
        m = matula(e.term)
        near = [CODES[x] for x in dict.fromkeys(flips(m).values()) if x != m]
        counts = ' | '.join(map(str, signature(e.term)))
        out.append(f"| **{e.code}** | {e.name} | `{write(e.term)}` | {kind(m)} | {m} | {counts} | {smaller(e.term)} | {', '.join(near)} |")
    return '\n'.join(out)


def page() -> str:
    kinds = Counter(kind(matula(e.term)) for e in ENTRIES)
    same = ties([e.term for e in ENTRIES])
    # The rule for one System more
    eight = carry_on([(e.code, e.term) for e in ENTRIES])
    missed = set(terms(8)) - {matula(t) for _, _, t in eight}
    assert missed == {3 ** 4, 11 * 11, 11 * 17, 17 * 17} and len(ENTRIES) == len(terms(7))
    parts = {
        'TOTAL': len(ENTRIES),
        'KINDS': f"{kinds['closed']} are closed, {kinds['open']} open and {kinds['bridge']} bridges",
        'CENTRES': centre_names(), 'VIRTUAL': NAMES[7][5], 'PLACES': places(), 'EIGHT': f'{len(eight)} of {len(terms(8))}',
        'TIES': f'{sum(map(len, same))} of them share their counts with another.', 'TABLE': table(),
        'DEFINITIONS': '\n'.join(['| Code | Definition |', '|---|---|'] + [f'| **{e.code}** | {define(e.term)} |' for e in ENTRIES])}
    text = INTRO
    for key, value in parts.items():
        text = text.replace(f'<<{key}>>', str(value))
    assert '<<' not in text
    return text
