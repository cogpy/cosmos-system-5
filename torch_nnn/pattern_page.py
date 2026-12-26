"""Writes docs/SEVEN_OPERATIONS.md. Use python3 -m torch_nnn.pattern_fit --page."""

from .operations import LAWS, MEANING, OPERATIONS
from .ngram import cycles
from .pattern_fit import (
    ASPECTS, PAIRINGS, PATTERNS, READERS_7, READERS_49, particular, ratings, readers_who_found, scores, universal,
)

SHOWN = PAIRINGS['list']

INTRO = '''# Seven operations

All of Campbell's terms, in every System, are solutions of one equation:

> **T = X · E(T)**: a centre, set apart, holding any collection of such things.

Written out in full it uses seven operations. This page gives what each of the seven does to each of the others, 49 laws in all, and tests how far the seven aspects of Pattern Dynamics fit them.

![The 49 laws, with the patterns that land on them](figures/seven-operations.svg)

## The seven

| Sign | Property | What it does |
|---|---|---|
| 1 | existence | nothing: the empty space |
| X | distinction | marks off one centre |
| · | conjunction | puts two things side by side |
| + | disjunction | one thing or another |
| ′ | transition | leaves one place open, where a centre can be added |
| ∘ | closure | puts a whole in at every centre |
| μ | recursion | applies a rule to its own results |

These are the standard operations on combinatorial species, and the laws are in the textbooks or follow from ones that are. "Any collection", E, is itself made from them: it is what is left the same when one is taken away, E′ = E, starting from E(∅) = 1.

**On the terms:**

- **X** round every term of one System gives the closed terms of the next.
- **′** gives the way from one System to the next. There are 95 places to add a centre to the 20 terms of System 5, and they lead to all 48 of System 6.
- **Without ·** no two centres can share a space, and each System keeps only its fully nested term, his Term 9 in System 4.
- **Without μ** what a centre holds can hold nothing, and each System keeps only the term with every centre apart, his Term 1.

## The 49 laws

One recipe fills every cell: **apply the column's operation to what the row's operation makes.** F, G, H and K are any species. A is grown by F, so A = X·F(A), and B is grown by whatever the row makes.

<<LAWS>>

Some cells give nothing at all, 0. A rule that must put exactly one more thing inside never finishes. A rule that is itself always growing never starts.

### In words

<<WORDS>>

## Pattern Dynamics

Tim Winton's [Pattern Dynamics](https://www.patterndynamics.net) has seven aspects, and a chart of 49 patterns in which each is the aspect of its column shaded by the aspect of its row. Pair the seven aspects with the seven operations and every pattern lands on a law. Under the pairing this project started from:

<<CHART>>

A number is how many of <<R49>> readers picked that law among their three for the pattern. No number means none did.

### Universal and particular

The chart is also the 49-point enneagram of [`torch_nnn/ngram.py`](../torch_nnn/ngram.py). Number the seven aspects from 1 to 7 in the chart's own order. A point of the enneagram is then a move from one side of the dotted heptagon to another, and that is a cell of the chart, from its row to its column.

![The chart as a matrix of moves, with its universal diagonal and seven cycles](figures/pattern-cycles.svg)

- **Universal:** the 7 still points are the diagonal, each aspect with itself: <<UNIVERSAL>>. In Campbell's System 4 the same diagonal is Terms 3, 6 and 9.
- **Particular:** the 42 moving points are all the other cells, in seven cycles of six. In System 4 they are Terms 1 4 2 8 5 7.
- **The order:** the next side is this side less the last one, on a clock of eight hours. A pattern in row a and column b goes to the one in row b and column b − a.

| Cycle | Profile | Points | Patterns, in order |
|---|---|---|---|
<<CYCLES>>

The **profile** is the first three rows visited, with a minus sign for hours counted back from 8. Its middle number is the sum of the outer two. The second half of a cycle is the same with every sign changed, so each pattern stands opposite its mirror image.

**The mirror** pairs aspect k with aspect 8 − k: Source with Rhythm, Dynamics with Polarity, Creativity with Structure, and Exchange with itself. In the earlier table mentioned below, the logic signs given to the aspects follow the same mirror. Source ∃ and Rhythm ∀ are dual, and so are Creativity ∨ and Structure ∧.

Which patterns are universal does not depend on how the aspects are numbered. Which ones share a cycle does. The order used above for the operations has the same mirror, and only two of its seven cycles are the same: the two that never visit Source or Rhythm. The eight rings in the `p49dyn-analysis` repository have the same diagonal and divide the other 42 differently again, by turning rows and columns together.

### How the fit was tested

There are 5040 ways to pair the seven with the seven. Readers were given the laws in the words above and the patterns with their published descriptions, both shuffled, with the operations and the aspects left out. Two tests were made:

- **Seven to seven:** <<R7>> readers rated how well each operation expresses each aspect.
- **49 to 49:** <<R49>> readers chose three laws for every pattern. The scores count getting the exact cell, and getting the column and the row.

| Pairing | Seven to seven | 49: exact cell | 49: column and row |
|---|---|---|---|
<<SCORES>>

The first row is the pairing above. The second is an earlier table, `PD 49 Table.pdf` in the `p49dyn` repository, which swaps Exchange and Creativity. The third is the one all <<R7>> readers of the seven descriptions gave the highest total.

### What the test says

- **Four aspects are settled by the seven-to-seven test:** Source is existence, Creativity is transition, Dynamics is closure and Rhythm is recursion. That agrees with the first pairing.
- **Three are not:** Polarity, Structure and Exchange share distinction, conjunction and disjunction, and the readers put them the other way round. To them Polarity is one or the other, Structure is an inside and an outside, and Exchange is two things present together.
- **Exchange and Creativity:** the descriptions of the two aspects favour the first pairing, and the 49 patterns favour the earlier table. Several Creativity patterns, such as Growth and Bifurcation, are about branching.
- **Cell by cell the fit is weak.** With the first pairing <<HITS>> of the 49 patterns were found by any reader, and four by all: Void, Pulse, Enantiodromia and Repetition. That is better than most pairings do, but it is not a dictionary from patterns to laws.

### Limits

- The readers were language models with an empty context, all the same model. They are not independent of each other.
- The laws were put into words here, by someone who had seen the names of the patterns. The recipe was fixed first, but the wording could still lean.
- The laws are statements about counting. The patterns are about living systems, and purpose, value and time have no counterpart in the laws.

The answers are in `torch_nnn/pattern_readings.json`. `python3 -m torch_nnn.pattern_fit` works out every score on this page from them.
'''


def _row(cells) -> str:
    return '| ' + ' | '.join(cells) + ' |'


def page() -> str:
    head = [_row([''] + [f'**{o}** {MEANING[o]}' for o in OPERATIONS]), _row(['---'] * 8)]
    laws = head + [_row([f'**{r}** {MEANING[r]}'] + [f'`{LAWS[c][r].formula}`' for c in OPERATIONS]) for r in OPERATIONS]
    words = []
    for c in OPERATIONS:
        words += [f'**{c}**, {MEANING[c]}, applied to:', '']
        words += [f'- **{r}** `{LAWS[c][r].formula}`. {LAWS[c][r].words}' for r in OPERATIONS] + ['']
    chart = [_row([''] + [f'**{a}** {SHOWN[a]}' for a in ASPECTS]), _row(['---'] * 8)]
    for r in ASPECTS:
        found = {c: readers_who_found(PATTERNS[r][c], SHOWN) for c in ASPECTS}
        chart.append(_row([f'**{r}** {SHOWN[r]}'] + [PATTERNS[r][c] + (f' **{found[c]}**' if found[c] else '') for c in ASPECTS]))
    table = []
    for which, tests in scores().items():
        signs = ', '.join(f'{a} {o}' for a, o in PAIRINGS[which].items())
        table.append(_row([signs] + [f'{value}, rank {place}' for value, place in tests.values()]))
    hits = sum(readers_who_found(n, SHOWN) > 0 for row in PATTERNS.values() for n in row.values())
    listed = [_row([letter, ', '.join(str(s).replace('-', '−') for s in signs), ' '.join(map(str, c)), ', '.join(names)])
              for letter, c, (signs, names) in zip('ABCDEFG', cycles(7), particular())]
    text = INTRO
    for mark, value in (('<<LAWS>>', '\n'.join(laws)), ('<<WORDS>>', '\n'.join(words).rstrip()), ('<<CHART>>', '\n'.join(chart)),
                        ('<<SCORES>>', '\n'.join(table)), ('<<R7>>', str(READERS_7)), ('<<R49>>', str(READERS_49)), ('<<HITS>>', str(hits)),
                        ('<<UNIVERSAL>>', ', '.join(universal())), ('<<CYCLES>>', '\n'.join(listed))):
        text = text.replace(mark, value)
    return text


SETTLED = {a: o for a, o in SHOWN.items() if max(ratings()[a], key=ratings()[a].get) == o}
