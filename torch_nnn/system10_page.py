"""Writes docs/SYSTEM10_TERMS.md and eight pages for each family in docs/system10. Use python3 -m torch_nnn.system10_terms --page."""

from collections import Counter
from typing import Dict, Sequence

from .faces import define, held, ties
from .flips import terms
from .interfaces import NAMES, matula, write
from .system5_terms import FUNCTION
from .system7_page import NOTATION, describe, fill, kinds, places, table
from .system7_terms import Entry, title
from .system10_terms import ENTRIES, PLACE, TERMS_10, part

INTRO = '''# The 1,842 terms of System 10

Every way of nesting ten centres, carried on from [the 719 terms of System 9](SYSTEM9_TERMS.md): a code, a name, a definition by [the faces of the simplex](FACES.md), the System 9 terms it is made from, and the terms one [flip](FLIPS.md) away. Each family has its own page, and seven more with the drawings.

<<FAMILIES>>

A family has the name of the System 4 term its codes begin with. A closed term has one centre round all the others, and an open one has a centre that stands alone. The pages part them by what is left without that centre, which is a System 9 term.

**What is certain and what is not.** The list is certain: <<TOTAL>> nestings, of which <<KINDS>>. So are the faces and the flips. The numbers on the centres are carried on from System 9, and with them the codes and the words.

**The drawings and relations** of every term are on the pages behind the numbers in the table above. They follow [the rule of System 7](SYSTEM7_TERMS.md) for how centres that share a space face each other. So ten make two pairs and two triads. Only one term has ten in one space, 10T1-3-3-3-3-3-3, and the pairs are put within the first of its triads.

## The centres

<<CENTRES>>

The new centre breaks out at 2 and pushes the others down, as at every step.

**Archetypal Knowledge is a third type.** Campbell's pattern of elaboration recurs every third System, and his Figure 48 ends here: an enneagram, with each term an enneagram of enneagrams. In System 4 the new centre was Knowledge and in System 7 it was Virtual Knowledge, and each was then divided in two and in three. System 10 begins the next group:

| | A new type | Divided in two | Divided in three | It is about |
|---|---|---|---|---|
| Knowledge | System 4 | System 5 | System 6 | what is |
| Virtual Knowledge | System 7 | System 8 | System 9 | what could be |
| Archetypal Knowledge | System 10 | – | – | what every case is a case of |

What is and what could be are both cases of something. An archetype is the pattern they are cases of, as every daisy is of the daisy. The recurrence is Campbell's. Reading it as types of knowledge is this project's.

**The words are his, though not for this.** In *A Fisherman's Guide* he works through System 4 with a daisy. Its centre 2, plain Knowledge, he calls "archetypal knowledge" several times there, between pp. 224 and 246: the pattern for all daisies, which each one's idea works through. So the phrase already belonged to centre 2. Here it names a centre of its own, apart from the kinds of knowledge that a single person has. To change it, change `NAMES[10]` in `torch_nnn/interfaces.py` and write these pages again.

## The codes

A code is the System 9 term that is left when Form(10) is taken away, with one more number for where (10) is.

<<PLACES>>

The first six are the rule of Systems 8 and 9. By themselves they reach <<SIX>>. **The seventh is new,** and one term needs it. It is tried last, so it only fills what is missing. With it the rule also reaches all 4,766 terms of System 11.

### The term that was missing

**<<CODE>>** is `<<NESTING>>`: <<NAME>>. It is two branches of the same shape, and each is one centre round two pairs of the same shape:

| | Round it all | One pair | The other pair |
|---|---|---|---|
| One branch | Role | Archetypal, holding Host Idea | Creative, holding Civic |
| The other branch | Conceptual | Somatic, holding Form | Emotional, holding Routines |

So Host Idea, the archetype and all that is virtual are on one side. What a person thinks, senses, feels, does by habit and is in the body are on the other. The two sides match centre for centre. It reads like a self facing itself: the part one would play, and the one who plays it. That is a reading of the names. What is certain is that no other term has two such branches and nothing else, and that it is the only one the older rule cannot reach.

In System 8 the terms beyond the rule had Form apart from Routines, on the side of the virtual kinds. Here Form and Routines are together again.

## Ten smaller terms on the faces

Rub out any one centre and a System 9 term is left on the opposite face. No two of the 1,842 have the same System 9 terms on their ten faces, even without counting how often each appears. Counting vertices, edges and faces alone leaves <<TIES>> of them sharing their counts with another.

The largest face a centre other than Form can hold has nine corners. It is an enneazetton.

## Writing it again

```bash
python3 -m torch_nnn.system10_terms --page
python3 -m torch_nnn.system10_terms <<CODE>>                       # one term
python3 tools/term_diagrams.py 10                                  # all the drawings
```
'''

FAMILY = '''# System 10: the <<NAME>> family

<<COUNT>> of [the 1,842 terms of System 10](../SYSTEM10_TERMS.md), those whose codes begin with 10T<<NUMBER>>.

The drawings of these terms, how their centres face each other and what they relate are on seven more pages: <<LINKS>>.

A name has seven parts: the System 4 term, then where Role Knowledge(5), Conceptual Knowledge(6), Somatic Knowledge(7), Emotional Knowledge(8), Routines(9) and Form(10) are.

## The table

The Matula number is the number of the tree. The columns v to y count the centres that hold a vertex, an edge, a face and so on, up to the whole.

<<TABLE>>

## Names, and what each centre holds

<<DEFINITIONS>>
'''


DRAWN = '''# System 10: the <<NAME>> family, <<WHICH>>

<<COUNT>> of [the <<OF>> terms of this family](T<<NUMBER>>.md), each with a passive and an active drawing and what it relates. <<WHAT>>

<<NOTATION>> A name has seven parts: the System 4 term, then where Role Knowledge(5), Conceptual Knowledge(6), Somatic Knowledge(7), Emotional Knowledge(8), Routines(9) and Form(10) are. Campbell drew none of these.

<<TERMS>>
'''

ROUND = 'Form(10) is round all the others. Without it, what is left is'
BESIDE = 'One centre stands alone, with nothing in it and nothing round it. Without it, what is left is'
PARTS = {
    'closed-closed': ('closed terms round a closed one', f'{ROUND} closed too.'),
    'closed-open': ('closed terms round an open one', f'{ROUND} open: a centre in it stands alone.'),
    'closed-bridge': ('closed terms round a bridge', f'{ROUND} a bridge: more than one part, and each holds something.'),
    'open-closed': ('open terms beside a closed one', f'{BESIDE} closed: one centre is round all the rest.'),
    'open-open': ('open terms beside an open one', f'{BESIDE} open too: another stands alone.'),
    'open-bridge': ('open terms beside a bridge', f'{BESIDE} a bridge: more than one part, and each holds something.'),
    'bridge': ('bridges', 'A bridge is neither closed nor open: it has more than one part, and each part holds something.')}


def centre_names() -> str:
    systems = range(4, 11)
    out = ['| Centre | ' + ' | '.join(f'System {n}' for n in systems) + ' |', '|---:|' + '---|' * len(systems)]
    for c in NAMES[10]:
        cells = [NAMES[n].get(c, '') for n in systems]
        out.append(f'| {c} | ' + ' | '.join(f'**{x}**' if c == 2 else x for x in cells) + ' |')
    return '\n'.join(out)


def families() -> str:
    out = ['| Family | Codes | Terms | Closed, round a closed one | round an open one | round a bridge | Open, beside a closed one | beside an open one | '
           'beside a bridge | Bridges |', '|---|---|---:|' + '---:|' * 7]
    for k in range(9, 0, -1):
        found = Counter(part(e.term) for e in ENTRIES if e.function == k)
        out.append(f'| [{FUNCTION[k]}](system10/T{k}.md) | 10T{k} | {sum(found.values())} | '
                   + ' | '.join(f'[{found[which]}](system10/T{k}-{which}.md)' if found[which] else '0' for which in PARTS) + ' |')
    return '\n'.join(out)


def missing() -> Entry:
    """The one term that needs the seventh place, once what the page says of it is seen to be so."""
    one, = (e for e in ENTRIES if e.where == 7)
    assert [sorted(held(one.term)[c.n]) for c in one.term] == [[1, 2, 3, 4, 5], [6, 7, 8, 9, 10]] and [c.n for c in one.term] == [5, 6]
    assert [sorted((p.n, p.inside[0].n) for p in c.inside) for c in one.term] == [[(2, 1), (3, 4)], [(7, 10), (8, 9)]]
    return one


def links(k: int, found: Sequence[Entry]) -> str:
    count = Counter(part(e.term) for e in found)
    each = [f'[{count[which]} {words}](T{k}-{which}.md)' for which, (words, _) in PARTS.items() if count[which]]
    return f"{', '.join(each[:-1])} and {each[-1]}"


def pages() -> Dict[str, str]:
    """Each page by its path in docs."""
    assert {matula(e.term) for e in ENTRIES} == set(terms(10)) and len(TERMS_10) == len(ENTRIES)
    one = missing()
    out = {'SYSTEM10_TERMS.md': fill(INTRO, {
        'FAMILIES': families(), 'TOTAL': f'{len(ENTRIES):,}', 'KINDS': kinds(ENTRIES), 'CENTRES': centre_names(), 'PLACES': places(ENTRIES, PLACE, 10),
        'SIX': f'{len(ENTRIES) - 1:,} of {len(ENTRIES):,}', 'CODE': one.code, 'NESTING': write(one.term), 'NAME': title(one),
        'TIES': f'{sum(map(len, ties([e.term for e in ENTRIES]))):,}'})}
    for k in range(9, 0, -1):
        found = [e for e in ENTRIES if e.function == k]
        out[f'system10/T{k}.md'] = fill(FAMILY, {
            'NAME': FUNCTION[k], 'COUNT': len(found), 'NUMBER': k, 'LINKS': links(k, found), 'TABLE': table(found, 10),
            'DEFINITIONS': '\n'.join(['| Code | Name | Definition |', '|---|---|---|'] + [f'| **{e.code}** | {title(e)} | {define(e.term)} |' for e in found])})
        for which, (words, what) in PARTS.items():
            these = [e for e in found if part(e.term) == which]
            assert not which.startswith('closed') or all([c.n for c in e.term] == [10] for e in these)
            if these:
                out[f'system10/T{k}-{which}.md'] = fill(DRAWN, {
                    'NAME': FUNCTION[k], 'WHICH': words, 'COUNT': len(these), 'OF': len(found), 'NUMBER': k, 'WHAT': what, 'NOTATION': NOTATION,
                    'TERMS': '\n'.join(describe(e, title(e), PLACE[e.where]) for e in these).rstrip()})
    return out
