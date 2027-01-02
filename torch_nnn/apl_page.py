"""Writes docs/APL_TERMS.md. Use python3 -m torch_nnn.apl --page."""

from math import prod

from .algebra import kind
from .apl import CODES, GROUPS, LARGER, TITLES, Group, chance, holders, nest, score, shapes, term, title, tops
from .interfaces import matula, write

TRIALS = 20000

INTRO = '''# The 36 sequences of A Pattern Language as terms

Christopher Alexander's 253 patterns run from regions down to ornaments, in 36 groups he calls sequences. Each pattern opens by naming larger patterns that it helps to complete and closes by naming smaller ones that complete it. Put every pattern inside the one it helps to complete and each sequence becomes a nesting of centres, so a sequence of n patterns is a term of System n.

![The 36 sequences drawn as nested circles](figures/apl-sequences.svg)

A pattern's number is written just before the bracket that closes it. `(((11)10)(9)8)` is pattern 8 holding 9 and 10, with 11 inside 10.

## What is settled and what is chosen

There are <<LINKS>> links from a pattern to a larger one, about six for each. So a pattern can often be put in several places, and something has to choose. Here it goes inside the **nearest** larger pattern in its sequence, the one closest before it in Alexander's order.

- **The exact nesting is usually a choice.** Only <<FIXED>> of the 36 sequences come out the same whichever way their links are followed. Taking the nearest pattern favours deep nestings, and taking the largest favours shallow ones.
- **Closed or not is never a choice.** What decides it is how many patterns have nothing larger in their own sequence, and that is a fact about the links. One such top makes the term closed: a single pattern that all the others help to complete, directly or through one another. <<CLOSED>> sequences are closed. Sequence 1 has only one pattern, which counts as open.
- **Open or bridge is settled for all but <<LOOSE>>.** With several tops the term is open if one of them stands alone and a bridge if they all hold something. In sequences <<UNSETTLED>> that depends on the choice.

## Is it more than chance?

Cut the same 253 patterns into runs of the same 36 lengths, in random order, <<TRIALS>> times, and compare:

| | Alexander's sequences | Average cut | Best cut |
|---|---:|---:|---:|
<<CHANCE>>

No random cut reached either number. The sequences are real units of the language: they keep their links to themselves, and they tend to gather under one pattern.

## The table

"Nestings" is how many different terms the links allow, out of all the ways to follow them.

<<TABLE>>

## Terms with names in Campbell's Systems

<<COUNT>> sequences have 4 to 10 patterns, so their terms are among those of Systems 4 to 10. The Term column has the nearest-pattern term and the last has every term the links allow. From [System 7](SYSTEM7_TERMS.md) on a name says where each centre is and not what the term is about. Where the links allow more than 20 terms, only their number is given.

<<NAMED>>

The match is one of shape. Patterns 205 to 208 can be read as Term 9 because each of them helps to complete the one before. That does not make them about what Campbell's Term 9 is about.

## The language as a whole

Followed across all 253, every pattern leads back to pattern 1, Independent Regions, with one exception. Pattern 18, Network of Learning, names nothing larger, and no earlier pattern names it: Alexander introduces it as another network, conceptual where transportation is physical. So the whole language has two tops, 1 and 18, whatever the choice.

Taking the nearest larger pattern puts 252 under pattern 1, itself included, and leaves 18 alone. Other choices give 18 some of the seven patterns that name it.

A pattern can also be read as the tree of everything below it. That cannot give each of the 253 a tree of its own: <<LEAVES>> of them hold nothing, so they would all be the same.

[`APL_WORLD.md`](APL_WORLD.md) takes each single pattern with its nearest eight, and gives all 253 a term of System 9.

## In the AtomSpace

[`atomspace/apl_terms.scm`](../atomspace/apl_terms.scm) joins the sequences to their terms, using the names that `cogpy/cog253` gives to Alexander's patterns and sequences, so the two can be loaded together. It keeps apart what the links settle (`helps-complete`, `top-of`, `has-kind`) and what is only the nearest reading (`nearest-holder`, `nearest-term`). [`atomspace/apl.scm`](../atomspace/apl.scm) answers questions about them:

```scheme
(load "atomspace/apl.scm")
(sequences-of-kind "closed")    ; the 17 that must be closed
(tops-of 11)                    ; (58 59 65)
(term-of-sequence 29)           ; ("T9" "Universal Hierarchy")
(same-shape 3)                  ; (4)
(one-flip-from 28)              ; (34)
```

## Source

*A Pattern Language* (Christopher Alexander, Sara Ishikawa, Murray Silverstein and others, Oxford University Press, 1977). Only its numbers, titles, headings and links are used here, read from saved web pages by [`tools/apl_links.py`](../tools/apl_links.py).

- A link counts if either end states it. Under a third are stated at both.
- References that run against the order of the book, 277 of them, are left out.
- The pages have 24 misprinted numbers, such as SUBCULTURE BOUNDARY (3) for 13. The title was followed. Nine references had lost their link and were restored.
- The page of pattern 56 is missing. Its links come from another list, which does not say which patterns are larger, so the lower numbers were taken to be.
'''


def codes(patterns) -> str:
    """Every named term the links allow, Campbell's or the proposed ones."""
    found = sorted({CODES[m][0] for m in shapes(patterns)})
    return ', '.join(found) if len(found) <= 20 else f'{len(found)} terms'


def row(g: Group) -> str:
    m = matula(term(g.patterns))
    ways = prod(len(h) or 1 for h in holders(g.patterns).values())
    heads = ', '.join(f'{title(n)} ({n})' for n in tops(g.patterns))
    span = f'{g.patterns[0]}–{g.patterns[-1]}' if len(g.patterns) > 1 else g.patterns[0]
    return f'| {g.number} | {g.heading} | {span} | {kind(m)} | {heads} | `{write(term(g.patterns))}` | {len(shapes(g.patterns))} of {ways} |'


def page() -> str:
    real = score([g.patterns for g in GROUPS])
    cuts = chance(TRIALS)
    kinds = {g.number: {kind(m) for m in shapes(g.patterns)} for g in GROUPS}
    loose = [n for n, k in kinds.items() if len(k) > 1]
    tables = []
    for category in ('Towns', 'Buildings', 'Construction'):
        tables += [f'### {category}\n', '| | Sequence | Patterns | Kind | Tops | Term | Nestings |', '|---:|---|---|---|---|---|---:|']
        tables += [row(g) for g in GROUPS if g.category == category] + ['']
    named = ['| | Sequence | Term | Name | All the links allow |', '|---:|---|---|---|---|']
    for g in GROUPS:
        if 4 <= len(g.patterns) <= 10:
            code, name = CODES[matula(term(g.patterns))]
            named.append(f'| {g.number} | {g.heading} | {code} | {name} | {codes(g.patterns)} |')
    lines = []
    for label, field in (('Links kept inside a sequence', 'links'), ('Closed sequences', 'closed')):
        found = [getattr(c, field) for c in cuts]
        assert max(found) < getattr(real, field)
        lines.append(f'| {label} | {getattr(real, field)} | {sum(found) / TRIALS:.0f} | {max(found)} |')
    everything = nest({n: max(h) if h else 0 for n, h in LARGER.items()})
    holding = set(max(h) for h in LARGER.values() if h)
    assert [c.n for c in everything] == [1, 18] and not everything[1].inside
    parts = {
        'LINKS': f'{sum(map(len, LARGER.values())):,}', 'FIXED': sum(len(shapes(g.patterns)) == 1 for g in GROUPS),
        'CLOSED': real.closed, 'LOOSE': {4: 'four'}[len(loose)],
        'UNSETTLED': ', '.join(map(str, loose[:-1])) + f' and {loose[-1]}', 'TRIALS': f'{TRIALS:,}',
        'COUNT': {36: 'Thirty-four'}[len(named)], 'CHANCE': '\n'.join(lines), 'TABLE': '\n'.join(tables).strip(), 'NAMED': '\n'.join(named),
        'LEAVES': len(TITLES) - len(holding)}
    text = INTRO
    for key, value in parts.items():
        text = text.replace(f'<<{key}>>', str(value))
    assert "<<" not in text
    return text
