"""Writes docs/SYSTEM7_TERMS.md. Use python3 -m torch_nnn.system7_terms --page."""

from collections import Counter
from pathlib import Path
from typing import Callable, Dict, Sequence

from .algebra import kind
from .faces import CODES, LETTERS, SYSTEM_3, Face, define, held, signature, smaller, ties, without
from .flips import flips, terms
from .interfaces import NAMES, Term, Words, matula, parse, relabel, write
from .polygraph import lowest, partition, placed, plus
from .system5_terms import FUNCTION, SYSTEM_4, TERMS_5
from .system7_terms import ENTRIES, PLACE, Entry, carry_on, title

INTRO = '''# The 115 terms of System 7

Every way of nesting seven centres, each with a code, a definition by [the faces of the simplex](FACES.md), the System 6 terms it is made from, and the terms one [flip](FLIPS.md) away.

**What is certain and what is not.** The list is certain: <<TOTAL>> nestings, of which <<KINDS>>. So are the faces and the flips, which need only the nesting. The numbers on the centres are carried on from System 6, and with them the codes and the words. In the sources used here Campbell draws no term of either.

**The drawings and relations** of every term are on a page for each family:

<<FAMILIES>>

They need a rule for how centres that share a space face each other, and Campbell gives it as far as five: two coalesce, three close on each other, four make two pairs, five a triad and a pair. So only pairs and triads face, there are as many triads as there can be, and no centre is left alone. Carried on, seven make two pairs and a triad. Only one term of System 7 has seven in one space, 7T1-3-3-3.

## The centres

<<CENTRES>>

**The new centre breaks out at 2 and pushes the others down.** Idea stays at 1, and Routine and Form move along by one each time. Campbell's own names do this at every step up to System 5: Routine comes between Idea and Form, then Knowledge between Idea and Routine, then Conscious Knowledge stands apart from Emotional Knowledge below it.

**Virtual Knowledge is a new type, not one more division of the old one.** It is knowledge of a part one could play, as through an avatar, and not of what is there. Campbell gives a reason to expect something new here. In *A Fisherman's Guide* he says the pattern of elaboration recurs every third System, and his Figure 48 calls System 7 an enneagram of enneagrams, as System 4 is an enneagram:

| | A new type | Divided in two | Divided in three |
|---|---|---|---|
| Knowledge | System 4 | System 5: Conscious, Emotional | System 6: Conceptual, Somatic, Emotional |
| Virtual Knowledge | System 7 | [System 8](SYSTEM8_TERMS.md): Civic, Role | [System 9](SYSTEM9_TERMS.md): Creative, Civic, Role |
| Archetypal Knowledge | [System 10](SYSTEM10_TERMS.md) | | |

The recurrence is his. The names from System 6 on, and reading the recurrence as types of knowledge, are this project's.

The four kinds of knowledge in System 7 can be told apart by what a person does with each:

| | A person | It is about |
|---|---|---|
| Virtual (2) | wills | what could be: aspiration, volition, intuition |
| Conceptual (3) | thinks | abstraction and reasoning |
| Somatic (4) | senses | perception and action |
| Emotional (5) | feels | relation and affect |

This too is the project's reading. The first pairing is not new: the drawing of [5T1-3](SYSTEM5_TERMS.md) came in a file named "virtual intuitive vision", though the title may not be Campbell's.

Emotional keeps its name and its place just before Routines, from 3 to 4 to 5. The one name that changes on the way down is Conscious. In System 6, with Conceptual apart from it, what is left is called Somatic. [The System 6 page](SYSTEM6_TERMS.md#the-centres) gives the reasons.

## The codes

A code is the System 6 term that is left when Form(7) is taken away, with one more number for where (7) is.

<<PLACES>>

**The codes count by Form(7), though the new centre in meaning is (2).** That is how Campbell's own codes go. <<COUNTING>> So the numbers in a code say where Routines and Form stand, and the names say what broke out.

This is the rule of [System 6](SYSTEM6_TERMS.md) with nothing added, and it reaches every term. **System 8 is where it runs out:** there it reaches <<EIGHT>>. The four it misses are the four pairs, 2+2+2+2, and three of those that split 4+4. [System 8](SYSTEM8_TERMS.md) adds what they need.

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


SYSTEMS = {2: {1: 'Idea', 2: 'Form'}, **{n: NAMES[n] for n in range(3, 8)}}


def centre_names() -> str:
    out = ['| Centre | ' + ' | '.join(f'System {n}' for n in SYSTEMS) + ' |', '|---:|' + '---|' * len(SYSTEMS)]
    for c in NAMES[7]:
        cells = [names.get(c, '') for names in SYSTEMS.values()]
        out.append(f'| {c} | ' + ' | '.join(f'**{x}**' if c == 2 and n > 2 else x for n, x in zip(SYSTEMS, cells)) + ' |')
    return '\n'.join(out)


def rub_out(term: Term, n: int) -> Dict[int, Face]:
    """What each centre holds once centre n is gone and those after it have closed up."""
    return held(relabel(without(term, n), {k: k - 1 for k in range(n + 1, 8)}))


def counting() -> str:
    """How often taking a centre away from Campbell's own terms gives back a term with his numbers."""
    three = [held(parse(t)) for t in SYSTEM_3.values()]
    form, second = (sum(rub_out(parse(t), n) in three for t in SYSTEM_4.values()) for n in (4, 2))
    his = [TERMS_5[code] for code in ('5T9-1', '5T1-1', '5T1-2')]
    by_form, by_second = ([rub_out(e.term, n) == held(parse(SYSTEM_4[e.function])) for e in his] for n in (5, 2))
    assert all(by_form) and by_second == [True, False, False]
    return (f'Taking Form(5) away from the three System 5 terms he coded leaves the System 4 term in the code each time, and taking (2) '
            f'away does so only for 5T9-1. From System 4 to 3 the two are close: his numbers come back for {form} terms of nine by Form '
            f'and {second} by (2).')


def families(entries: Sequence[Entry]) -> str:
    system = entries[0].code.split('T')[0]
    out = ['| Family | Codes | Terms |', '|---|---|---:|']
    for k in range(9, 0, -1):
        out.append(f"| [{FUNCTION[k]}](system{system}/T{k}.md) | {system}T{k} | {sum(e.function == k for e in entries)} |")
    return '\n'.join(out)


def describe(e: Entry, name: str, where: str) -> str:
    """One term with its drawing, how its centres face each other, and what it relates."""
    w = Words(e.term, 1, e.function)
    system = e.code.split('T')[0]
    lines = [f'### {e.code} {name}', '', f'![{e.code}](../figures/system{system}/{e.code}.svg)', '',
             f'`{write(e.term)}`: {e.before} with Form({system}) {where}.', '', placed(e.term), '', ' '.join(w.arrangement()), '']
    said = w.relations()
    lines += [f'- **{label}** {path}: {text}.' for label, path, text in said] + ([''] if said else [])
    end = ' '.join(w.notes())
    return '\n'.join(lines + ([end, ''] if end else []))


NOTATION = '''The notation is that of [System 5](../SYSTEM5_TERMS.md). A path such as `6 -> 5 -> 1` runs from the light behind centre 6 through 5 to the light behind 1. R is a circuit between two centres, and P goes out to D on its own.'''

FAMILY = '''# System <<SYSTEM>>: the <<NAME>> family

<<COUNT>> of [the <<TOTAL>> terms of System <<SYSTEM>>](../SYSTEM<<SYSTEM>>_TERMS.md), those whose codes begin with <<SYSTEM>>T<<NUMBER>>, each with a passive and an active drawing and what it relates.

<<NOTATION>> <<PARTS>> Campbell drew none of these.

<<TERMS>>
'''


def family_pages(entries: Sequence[Entry], name: Callable[[Entry], str], where: Dict[int, str], parts: str) -> Dict[str, str]:
    """A page for each family, by its path in docs."""
    system, out = entries[0].code.split('T')[0], {}
    for k in range(9, 0, -1):
        found = [e for e in entries if e.function == k]
        out[f'system{system}/T{k}.md'] = fill(FAMILY, {
            'SYSTEM': system, 'NAME': FUNCTION[k], 'COUNT': len(found), 'TOTAL': len(entries), 'NUMBER': k, 'NOTATION': NOTATION, 'PARTS': parts,
            'TERMS': '\n'.join(describe(e, name(e), where[e.where]) for e in found).rstrip()})
    return out


def pages() -> Dict[str, str]:
    """Each page by its path in docs."""
    return {'SYSTEM7_TERMS.md': page(), **family_pages(
        ENTRIES, title, PLACE, 'A name is the System 4 term, then where Emotional Knowledge(5), Routines(6) and Form(7) are.')}


def write_pages(docs: Path, found: Dict[str, str]) -> None:
    for name, text in found.items():
        (docs / name).parent.mkdir(exist_ok=True)
        (docs / name).write_text(text, encoding='utf-8')
        print(name)


def places(entries: Sequence[Entry], where: Dict[int, str], form: int) -> str:
    count = Counter(e.where for e in entries)
    return '\n'.join([f'| Last number | Form({form}) is | Terms |', '|---|---|---:|'] + [f'| {k} | {text} | {count[k]} |' for k, text in where.items()])


def table(entries: Sequence[Entry], system: int, extra: str = '', say: Callable[[int], str] = str) -> str:
    """One row a term. With extra, a last column of that name, filled by say from the Matula number."""
    letters = ' | '.join(LETTERS[:system])
    out = [f'| Code | Family | Nesting | Kind | Partition | Matula | Orbit | {letters} | System {system - 1} terms on its faces | One flip away |' + (f' {extra} |' if extra else ''),
           '|---|---|---|---|---|---:|---:|' + '---:|' * system + '---|---|' + ('---|' if extra else '')]
    for e in entries:
        m = matula(e.term)
        near = [CODES[x] for x in dict.fromkeys(flips(m).values()) if x != m]
        counts = ' | '.join(map(str, signature(e.term)))
        out.append(f"| **{e.code}** | {e.name} | `{write(e.term)}` | {kind(m)} | {plus(partition(m))} | {m} | {lowest(m)} | {counts} | {smaller(e.term)} | {', '.join(near)} |" + (f' {say(m)} |' if extra else ''))
    return '\n'.join(out)


def kinds(entries: Sequence[Entry]) -> str:
    count = Counter(kind(matula(e.term)) for e in entries)
    return f"{count['closed']} are closed, {count['open']} open and {count['bridge']} bridges"


def definitions(entries: Sequence[Entry]) -> str:
    return '\n'.join(['| Code | Definition |', '|---|---|'] + [f'| **{e.code}** | {define(e.term)} |' for e in entries])


def fill(text: str, parts: Dict[str, object]) -> str:
    for key, value in parts.items():
        text = text.replace(f'<<{key}>>', str(value))
    assert '<<' not in text
    return text


def page() -> str:
    same = ties([e.term for e in ENTRIES])
    # The rule for one System more
    eight = carry_on([(e.code, e.term) for e in ENTRIES])
    missed = set(terms(8)) - {matula(t) for _, _, t in eight}
    assert missed == {3 ** 4, 11 * 11, 11 * 17, 17 * 17} and len(ENTRIES) == len(terms(7))
    return fill(INTRO, {
        'TOTAL': len(ENTRIES), 'KINDS': kinds(ENTRIES), 'FAMILIES': families(ENTRIES), 'CENTRES': centre_names(), 'COUNTING': counting(),
        'PLACES': places(ENTRIES, PLACE, 7), 'EIGHT': f'{len(eight)} of {len(terms(8))}',
        'TIES': f'{sum(map(len, same))} of them share their counts with another.', 'TABLE': table(ENTRIES, 7),
        'DEFINITIONS': definitions(ENTRIES)})
