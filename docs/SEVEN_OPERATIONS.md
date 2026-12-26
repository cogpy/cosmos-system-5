# Seven operations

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

|  | **1** existence | **X** distinction | **·** conjunction | **+** disjunction | **′** transition | **∘** closure | **μ** recursion |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **1** existence | `1(∅) = 1` | `X·1 = X` | `1·H = H` | `1 + H` | `1′ = 0` | `1(H) = 1` | `B = X·1 = X` |
| **X** distinction | `X(∅) = 0` | `X·X = X²` | `X·H = H with a point set by it` | `X + H` | `X′ = 1` | `X(H) = H` | `B = X·B, so B = 0` |
| **·** conjunction | `(F·G)(∅) = F(∅)·G(∅)` | `X·(F·G) = (X·F)·G` | `(F·G)·H = F·(G·H)` | `F·G + F·K = F·(G+K)` | `(F·G)′ = F′·G + F·G′` | `(F·G)(H) = F(H)·G(H)` | `B = X·F(B)·G(B)` |
| **+** disjunction | `(F+G)(∅) = F(∅)+G(∅)` | `X·(F+G) = X·F + X·G` | `(F+G)·H = F·H + G·H` | `(F+G)+H = H+(G+F)` | `(F+G)′ = F′ + G′` | `(F+G)(H) = F(H) + G(H)` | `B = X·F(B) + X·G(B)` |
| **′** transition | `F′(∅) = F on one point` | `X·F′ = F with one point picked out` | `F′·H + F·H′ = (F·H)′` | `F′ + K′ = (F+K)′` | `F″ = F with two open places` | `F′(H)·H′ = F(H)′` | `B = X·F′(B)` |
| **∘** closure | `F(G)(∅) = F(∅)` | `X·F(G) = one more level` | `F(G)·K(G) = (F·K)(G)` | `F(G) + K(G) = (F+K)(G)` | `F(G)′ = F′(G)·G′` | `F(G)(H) = F(G(H))` | `B = X·F(C), C = G(B)` |
| **μ** recursion | `A(∅) = 0` | `X·A = what holds exactly one A` | `A·H = X·F(A)·H` | `A + H = X·F(A) + H` | `A′ = F(A)·(1 + P + P² + …), P = X·F′(A)` | `A(H) = B, where B = H·F(B)` | `B = X·A(B), so B = 0` |

Some cells give nothing at all, 0. A rule that must put exactly one more thing inside never finishes. A rule that is itself always growing never starts.

### In words

**1**, existence, applied to:

- **1** `1(∅) = 1`. Given nothing, there is one thing to have: nothing.
- **X** `X(∅) = 0`. Given nothing, no single point can be marked off.
- **·** `(F·G)(∅) = F(∅)·G(∅)`. Given nothing, two things side by side are what each is by itself on nothing, taken together.
- **+** `(F+G)(∅) = F(∅)+G(∅)`. Given nothing, a choice of two things is still a choice of two.
- **′** `F′(∅) = F on one point`. Given nothing, a thing with an open place is the thing on a single point.
- **∘** `F(G)(∅) = F(∅)`. Given nothing to fill it with, the outer form is left by itself.
- **μ** `A(∅) = 0`. Given nothing, nothing can grow.

**X**, distinction, applied to:

- **1** `X·1 = X`. A mark round nothing is one bare point.
- **X** `X·X = X²`. A mark round a mark is two points, told apart as outer and inner.
- **·** `X·(F·G) = (X·F)·G`. A new point round two things side by side can be taken as belonging to either one.
- **+** `X·(F+G) = X·F + X·G`. A new point round a choice is a choice between two marked things.
- **′** `X·F′ = F with one point picked out`. A point set in the open place is a thing with one of its own points singled out.
- **∘** `X·F(G) = one more level`. A new point outside a filled form adds one level above everything in it.
- **μ** `X·A = what holds exactly one A`. A new point round a grown thing gives a thing with a single way in.

**·**, conjunction, applied to:

- **1** `1·H = H`. Putting something beside nothing leaves it as it was.
- **X** `X·H = H with a point set by it`. A single point beside a thing is the same as a point round it.
- **·** `(F·G)·H = F·(G·H)`. Things side by side can be grouped in any order, and the whole is the same.
- **+** `(F+G)·H = F·H + G·H`. A choice beside a thing is a choice of two pairs that share it.
- **′** `F′·H + F·H′ = (F·H)′`. An open thing beside a closed one is one of the two ways the pair can be open.
- **∘** `F(G)·K(G) = (F·K)(G)`. Two forms side by side, filled alike, are one larger form filled that way.
- **μ** `A·H = X·F(A)·H`. A grown thing beside another keeps its outer point round its own contents only.

**+**, disjunction, applied to:

- **1** `1 + H`. Either nothing, or a thing.
- **X** `X + H`. Either a single point, or a thing.
- **·** `F·G + F·K = F·(G+K)`. A choice between two pairs that share a part is that part beside a choice.
- **+** `(F+G)+H = H+(G+F)`. Alternatives can be taken in any order and each stands for the others equally.
- **′** `F′ + K′ = (F+K)′`. A choice of two open things is one choice that is open.
- **∘** `F(G) + K(G) = (F+K)(G)`. A choice of two forms filled alike is a chosen form, then filled.
- **μ** `A + H = X·F(A) + H`. Either go on growing by the rule, or take something else.

**′**, transition, applied to:

- **1** `1′ = 0`. Nothing has no place that could be opened.
- **X** `X′ = 1`. Opening the only point there is leaves nothing.
- **·** `(F·G)′ = F′·G + F·G′`. When a pair opens, one part opens while the other holds, or the reverse.
- **+** `(F+G)′ = F′ + G′`. When a choice opens, each alternative opens by itself.
- **′** `F″ = F with two open places`. Opening an open thing gives a first open place and a second.
- **∘** `F(G)′ = F′(G)·G′`. When a filled form opens, it opens in one of the fillings and in the outer form there, together.
- **μ** `A′ = F(A)·(1 + P + P² + …), P = X·F′(A)`. Where a grown thing can grow next, there is a path from its outermost point to that place.

**∘**, closure, applied to:

- **1** `1(H) = 1`. Filling nothing changes nothing.
- **X** `X(H) = H`. A whole put in the place of a single point is that whole.
- **·** `(F·G)(H) = F(H)·G(H)`. Filling a pair fills both parts in the same way.
- **+** `(F+G)(H) = F(H) + G(H)`. Filling a choice fills whichever is chosen.
- **′** `F′(H)·H′ = F(H)′`. An open form can be filled everywhere but at its open place.
- **∘** `F(G)(H) = F(G(H))`. Fill within fill: whichever is done first, the result is the same whole.
- **μ** `A(H) = B, where B = H·F(B)`. Filling every point of a grown thing is the same as growing with the filling from the start.

**μ**, recursion, applied to:

- **1** `B = X·1 = X`. A rule that puts nothing inside stops after one point.
- **X** `B = X·B, so B = 0`. A rule that must put exactly one more inside never ends, so it finishes nothing.
- **·** `B = X·F(B)·G(B)`. Every point holds two groups side by side, each grown by the whole rule.
- **+** `B = X·F(B) + X·G(B)`. At every point the rule chooses again between two ways to go on.
- **′** `B = X·F′(B)`. Every point holds an arrangement with one place left open, taken by the point itself.
- **∘** `B = X·F(C), C = G(B)`. Two rules take turns: each level of one turns into a level of the other.
- **μ** `B = X·A(B), so B = 0`. A rule that is itself always growing has no first step, so it repeats without ever starting.

## Pattern Dynamics

Tim Winton's [Pattern Dynamics](https://www.patterndynamics.net) has seven aspects, and a chart of 49 patterns in which each is the aspect of its column shaded by the aspect of its row. Pair the seven aspects with the seven operations and every pattern lands on a law. Under the pairing this project started from:

|  | **Source** 1 | **Polarity** X | **Structure** · | **Exchange** + | **Creativity** ′ | **Dynamics** ∘ | **Rhythm** μ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Source** 1 | Void **4** | Masculine/Feminine | Field | Flow | Elegance | Harmony | Resonance |
| **Polarity** X | Resource | Concentration/Diffusion **1** | Holon | Balance | Bifurcation | Agency/Communion | Swing |
| **Structure** · | Transformity | Input/Output | Hierarchy | Capture | Adaptation | Synergy | Cadence **1** |
| **Exchange** + | Power | Flows/Stores | Network | Trade **1** | Growth | Feedback | Pulse **4** |
| **Creativity** ′ | Autopoiesis | Order/Chaos | Complexity | Uniqueness | Emergence | Spontaneity | Synchronisation |
| **Dynamics** ∘ | Pattern | Competition/Cooperation | Holarchy | Process | Evolution | System **2** | Enantiodromia **4** |
| **Rhythm** μ | Energy **1** | Expand/Contract | Boundary **3** | Cycle | Seed **1** | Iterate **1** | Repetition **4** |

A number is how many of 4 readers picked that law among their three for the pattern. No number means none did.

### Universal and particular

The chart is also the 49-point enneagram of [`torch_nnn/ngram.py`](../torch_nnn/ngram.py). Number the seven aspects from 1 to 7 in the chart's own order. A point of the enneagram is then a move from one side of the dotted heptagon to another, and that is a cell of the chart, from its row to its column.

![The chart as a matrix of moves, with its universal diagonal and seven cycles](figures/pattern-cycles.svg)

- **Universal:** the 7 still points are the diagonal, each aspect with itself: Void, System, Emergence, Trade, Hierarchy, Concentration/Diffusion, Repetition. In Campbell's System 4 the same diagonal is Terms 3, 6 and 9.
- **Particular:** the 42 moving points are all the other cells, in seven cycles of six. In System 4 they are Terms 1 4 2 8 5 7.
- **The order:** the next side is this side less the last one, on a clock of eight hours. A pattern in row a and column b goes to the one in row b and column b − a.

| Cycle | Profile | Points | Patterns, in order |
|---|---|---|---|
| A | 1, 2, 1 | 1 8 6 48 41 43 | Harmony, Pattern, Resonance, Expand/Contract, Swing, Energy |
| B | 1, 3, 2 | 2 16 13 47 33 36 | Elegance, Spontaneity, Enantiodromia, Boundary, Input/Output, Resource |
| C | 1, 4, 3 | 3 24 20 46 25 29 | Flow, Growth, Synchronisation, Cycle, Network, Transformity |
| D | 1, −3, 4 | 4 32 27 45 17 22 | Field, Capture, Pulse, Seed, Uniqueness, Power |
| E | 1, −2, −3 | 5 40 34 44 9 15 | Masculine/Feminine, Holon, Cadence, Iterate, Evolution, Autopoiesis |
| F | 2, 4, 2 | 10 23 12 39 26 37 | Process, Feedback, Competition/Cooperation, Balance, Flows/Stores, Agency/Communion |
| G | 2, −3, 3 | 11 31 19 38 18 30 | Holarchy, Adaptation, Order/Chaos, Bifurcation, Complexity, Synergy |

The **profile** is the first three rows visited, with a minus sign for hours counted back from 8. Its middle number is the sum of the outer two. The second half of a cycle is the same with every sign changed, so each pattern stands opposite its mirror image.

**The mirror** pairs aspect k with aspect 8 − k: Source with Rhythm, Dynamics with Polarity, Creativity with Structure, and Exchange with itself. In the earlier table mentioned below, the logic signs given to the aspects follow the same mirror. Source ∃ and Rhythm ∀ are dual, and so are Creativity ∨ and Structure ∧.

Which patterns are universal does not depend on how the aspects are numbered. Which ones share a cycle does. The order used above for the operations has the same mirror, and only two of its seven cycles are the same: the two that never visit Source or Rhythm. The eight rings in the `p49dyn-analysis` repository have the same diagonal and divide the other 42 differently again, by turning rows and columns together.

### How the fit was tested

There are 5040 ways to pair the seven with the seven. Readers were given the laws in the words above and the patterns with their published descriptions, both shuffled, with the operations and the aspects left out. Two tests were made:

- **Seven to seven:** 6 readers rated how well each operation expresses each aspect.
- **49 to 49:** 4 readers chose three laws for every pattern. The scores count getting the exact cell, and getting the column and the row.

| Pairing | Seven to seven | 49: exact cell | 49: column and row |
|---|---|---|---|
| Source 1, Polarity X, Structure ·, Exchange +, Creativity ′, Dynamics ∘, Rhythm μ | 266, rank 21 | 59, rank 115 | 466, rank 122 |
| Source 1, Polarity X, Structure ·, Exchange ′, Creativity +, Dynamics ∘, Rhythm μ | 243, rank 65 | 59, rank 115 | 521, rank 11 |
| Source 1, Polarity +, Structure X, Exchange ·, Creativity ′, Dynamics ∘, Rhythm μ | 328, rank 1 | 66, rank 53 | 498, rank 44 |

The first row is the pairing above. The second is an earlier table, `PD 49 Table.pdf` in the `p49dyn` repository, which swaps Exchange and Creativity. The third is the one all 6 readers of the seven descriptions gave the highest total.

### What the test says

- **Four aspects are settled by the seven-to-seven test:** Source is existence, Creativity is transition, Dynamics is closure and Rhythm is recursion. That agrees with the first pairing.
- **Three are not:** Polarity, Structure and Exchange share distinction, conjunction and disjunction, and the readers put them the other way round. To them Polarity is one or the other, Structure is an inside and an outside, and Exchange is two things present together.
- **Exchange and Creativity:** the descriptions of the two aspects favour the first pairing, and the 49 patterns favour the earlier table. Several Creativity patterns, such as Growth and Bifurcation, are about branching.
- **Cell by cell the fit is weak.** With the first pairing 12 of the 49 patterns were found by any reader, and four by all: Void, Pulse, Enantiodromia and Repetition. That is better than most pairings do, but it is not a dictionary from patterns to laws.

### Limits

- The readers were language models with an empty context, all the same model. They are not independent of each other.
- The laws were put into words here, by someone who had seen the names of the patterns. The recipe was fixed first, but the wording could still lean.
- The laws are statements about counting. The patterns are about living systems, and purpose, value and time have no counterpart in the laws.

The answers are in `torch_nnn/pattern_readings.json`. `python3 -m torch_nnn.pattern_fit` works out every score on this page from them.
