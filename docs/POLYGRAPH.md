# Systems 1 to 10 as one polygraph

How each System grows out of the one below, with the chance of every step. Partitions, terms and orbits are drawn together, so each term can be found by what it is made of and by what it can be turned into.

**To look at it, open `docs/polygraph/index.html`** in a browser. The same groups are written out for each System: [1](polygraph/system1.md), [2](polygraph/system2.md), [3](polygraph/system3.md), [4](polygraph/system4.md), [5](polygraph/system5.md), [6](polygraph/system6.md), [7](polygraph/system7.md), [8](polygraph/system8.md), [9](polygraph/system9.md) and [10](polygraph/system10.md).

A [polygraph](https://ncatlab.org/nlab/show/computad) has points, arrows between points, and faces that say when two paths of arrows come to the same.

## The points

Each System has three sorts, and each is a list that has been counted for other reasons.

- **Partitions** of n ([A000041](https://oeis.org/A000041)): the sizes of the outermost circles of a term, each with what is in it.
- **Terms** ([A000081](https://oeis.org/A000081)): the ways to nest n centres, which are the rooted trees with n + 1 nodes.
- **Orbits** ([A000055](https://oeis.org/A000055)): the free trees with n + 1 nodes. All terms that [flips](FLIPS.md) can turn into one another are one orbit.

| System | Partitions | Terms | Orbits | Ways to grow |
|---:|---:|---:|---:|---:|
| [1](polygraph/system1.md) | 1 | 1 | 1 | 2 |
| [2](polygraph/system2.md) | 2 | 2 | 1 | 5 |
| [3](polygraph/system3.md) | 3 | 4 | 2 | 13 |
| [4](polygraph/system4.md) | 5 | 9 | 3 | 35 |
| [5](polygraph/system5.md) | 7 | 20 | 6 | 95 |
| [6](polygraph/system6.md) | 11 | 48 | 11 | 262 |
| [7](polygraph/system7.md) | 15 | 115 | 23 | 727 |
| [8](polygraph/system8.md) | 22 | 286 | 47 | 2,033 |
| [9](polygraph/system9.md) | 30 | 719 | 106 | 5,714 |
| [10](polygraph/system10.md) | 42 | 1,842 | 235 |  |
| **All** | **138** | **3,046** | **435** | **8,886** |

## The arrows

**Growing leads from a System to the next.** Put one more circle, with nothing in it, into any of the n + 1 spaces of a term, each as likely as the next. An order of putting the circles in is a *history*. There are n! of them, and a term is as likely as the share of histories that lead to it. That share is (n + 1) / (γσ), where γ multiplies the sizes of all subtrees and σ is the number of symmetries. It is the weight a tree has in a B-series.

The ways to grow are as many as the rooted trees with one node marked ([A000107](https://oeis.org/A000107)): two spaces of a term that are really different never make the same term.

**Flipping stays in a System.** To turn a circle with k centres in it, itself included, multiplies the number of histories by k / (n + 1 - k). For T8, with four centres in its one circle, that is 4 to 1. So the odds of a flip can be read from the partition.

**Filling links a partition to the smaller Systems.** A circle of size k holds k - 1 centres, and they are arranged as one of the terms of System k - 1. A Matula number says this outright: 529 is p(9) x p(9), and 9 is T3, so 10T3-1-3-2-4-2-7 is the partition 5 + 5 with T3 in both circles. Given the sizes, every circle is filled on its own, by the chances of the smaller System.

## The faces

- **Two circles put in different spaces can go in either order.** Any history of a term can be changed into any other of its histories by such swaps alone.
- **Growing and then taking the partition is the same as taking the partition and then growing.** So the partitions grow by themselves: a new circle stands alone with the chance 1 / (n + 1), and goes into one of the circles of size k with the chance k / (n + 1) for each. The share of a partition is then the share of all permutations of n things whose cycles have those lengths.
- **The same holds for orbits**, which also grow by themselves.

**A circle can also go on a wall,** half in and half out. Then it is a door between the two terms it makes by going in or coming out. So the terms that grow from one term are joined up, as its spaces are by its walls. [`CROSSINGS.md`](CROSSINGS.md) follows these doors, which join all the terms of a System, and compares them with what Campbell calls coalesced.

All of this is checked exactly, with fractions, for every term of the ten Systems.

## What it shows

**1. Closed terms are many but hard to come by.** From System 2 on there are as many closed terms as open ones. Yet the closed ones together have only 1 / n of the histories, and the open ones soon have 63%, which is 1 - 1/e. That is the chance that someone gets their own hat back when hats are handed out at random: an open term is one with a circle on its own, just as such a permutation leaves something in its place.

| System | Closed: terms | histories | Open: terms | histories | Bridges: terms | histories |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 50% | 50% | 50% | 50% | 0% | 0% |
| 3 | 50% | 33.3% | 50% | 66.7% | 0% | 0% |
| 4 | 44.4% | 25% | 44.4% | 62.5% | 11.1% | 12.5% |
| 5 | 45% | 20% | 45% | 63.3% | 10% | 16.7% |
| 6 | 41.7% | 16.7% | 41.7% | 63.2% | 16.7% | 20.1% |
| 7 | 41.7% | 14.3% | 41.7% | 63.2% | 16.5% | 22.5% |
| 8 | 40.2% | 12.5% | 40.2% | 63.2% | 19.6% | 24.3% |
| 9 | 39.8% | 11.1% | 39.8% | 63.2% | 20.4% | 25.7% |
| 10 | 39% | 10% | 39% | 63.2% | 21.9% | 26.8% |

**2. Bridges come in kinds, and a new one begins in every second System.** A bridge is called by its smallest circle: 7 + 3 is a 3-bridge. Two circles of k first fit in System 2k, so 2-bridges begin at 2 + 2 in System 4, 3-bridges at 3 + 3 in System 6, 4-bridges at 4 + 4 in System 8 and 5-bridges at 5 + 5 in System 10. The first of a kind has 1 / (2k²) of the histories.

One more circle does one of three things to a bridge. It leaves it in its kind, or moves it to the next, when the only smallest circle gets larger, or stands alone and makes the term open. No kind is skipped. In larger and larger Systems the shares settle, for the 2-, 3-, 4- and 5-bridges, at 14.5%, 6.3%, 3.5%, 2.3%.

| System | 2-bridges: terms | histories | 3-bridges: terms | histories | 4-bridges: terms | histories | 5-bridges: terms | histories |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 12.5% |  |  |  |  |  |  |
| 5 | 2 | 16.7% |  |  |  |  |  |  |
| 6 | 5 | 14.6% | 3 | 5.56% |  |  |  |  |
| 7 | 11 | 14.2% | 8 | 8.33% |  |  |  |  |
| 8 | 28 | 14.5% | 18 | 6.67% | 10 | 3.12% |  |  |
| 9 | 67 | 14.5% | 44 | 6.17% | 36 | 5% |  |  |
| 10 | 171 | 14.5% | 108 | 6.15% | 80 | 4.17% | 45 | 2% |

The codes show the same. Every place for Form beyond the first three was first needed where a kind begins: 4 by 3 + 3, 5 and 6 by 4 + 4, and 7 by 5 + 5. Only 5 was needed by another at the same time, 2 + 2 + 2 + 2.

**3. Every orbit has one lowest number.** Every flip makes the Matula number larger or smaller, unless it gives the term back. In each of the 435 orbits just one term is lower than all its flips, so going down always ends at the same place, after 5 flips at most. In 425 of them that is the balanced view, in which no circle has more than half of everything in it. The others are one in System 2 and two in System 3, which are too small for it, and 7 in System 10. So the number is a fair measure of how lopsided a view is. This is found by looking, not proved, and may fail further on. An orbit is called by its lowest number here.

**4. The balanced view is the likeliest single place to look from.** That follows from the odds of a flip: turning out a circle with more than half of everything in it always gains histories. But places that are alike add up to one term, and in 37 orbits such a term has more histories than the balanced one. The first is in System 4. T3, two pairs side by side, has 3, and T5, which looks out from inside either pair, has 4.

**5. A term is nearly settled by its partition and its orbit.** In System 10, 882 of the 1,842 terms are the only one with their partition in their orbit, and no more than 5 share both.

**6. Places 1 and 3 in the codes are one step.** To put Form round everything is to put it on its own and then turn it inside out. That is why there are as many closed terms as open ones.

**7. Some terms are their own flip.** They are k x p(k): a circle beside exactly what it holds. Only odd Systems have them: 1, 1, 2, 4, 9 in Systems 1, 3, 5, 7 and 9, as many as there are ways to fill one circle with half of everything.

**8. Campbell's System 4** falls into a chain, a spider and a star. T2, Idea Creation, is the likeliest of his terms.

| Orbit | Shape | His terms | Share of histories |
|---:|---|---|---:|
| 9 | chain of 5 | T3 Idea Transference (12.5%), T5 Physical Action (16.7%), T9 Universal Hierarchy (4.17%) | 33.3% |
| 12 | spider with legs 2, 1, 1 | T2 Idea Creation (25%), T8 Balanced Response (12.5%), T4 Organized Input (16.7%), T7 Quantized Memory (4.17%) | 58.3% |
| 16 | star of 4 | T1 Perception of Need (4.17%), T6 Corporeal Body (4.17%) | 8.33% |

**9. The likeliest terms** have one circle of each size, or nearly.

| System | Term | Name | Partition | Share of histories |
|---:|---|---|---|---:|
| 3 | S3-2 | Means | 2 + 1 | 50% |
| 4 | T2 | Idea Creation | 2 + 1 + 1 | 25% |
| 5 | 5T3-3 | Idea Transference, Held Against Form | 2 + 2 + 1 | 12.5% |
| 5 | 5T8-3 | Balanced Response, Answered by Form | 4 + 1 | 12.5% |
| 6 | 6T5-3-2 | Physical Action, Facing Routines Round Form | 3 + 2 + 1 | 8.33% |
| 6 | 6T4-3-2 | Organized Input, Facing Routines Round Form | 3 + 2 + 1 | 8.33% |
| 7 | 7T8-3-3-2 | Balanced Response, Facing Emotion, and Routines Round Form | 4 + 2 + 1 | 6.25% |
| 8 | 8T8-3-3-3-2 | Balanced Response, Facing the Senses and Emotion, and Routines Round Form | 4 + 2 + 1 + 1 | 3.12% |
| 9 | 9T3-3-2-4-2-3 | Idea Transference, Facing Thought Round the Senses and Emotion Round Routines, and Form | 4 + 2 + 2 + 1 | 1.56% |
| 10 | 10T8-3-2-2-3-3-2 | Balanced Response, Facing a Role Round Thought Round the Senses, and Emotion, and Routines Round Form | 4 + 3 + 2 + 1 | 1.04% |
| 10 | 10T8-3-2-4-3-3-2 | Balanced Response, Facing a Role Round Thought and the Senses, and Emotion, and Routines Round Form | 4 + 3 + 2 + 1 | 1.04% |

## What it changed in the names

Campbell named the terms of Systems 1 to 4 and some of System 5, and those names stay. The others are this project's.

- **Names.** In Systems 6 to 10 a name said where each centre was, one at a time, and a System 10 name had seven parts. Grouped by partition, it is plain which of these belong to one circle. So steps of one kind in a row are said once, and a centre is said together with what it is round. "Held in a Role, Held in Thought, Held in the Senses, Held in Emotion, Facing Routines, Routines Filled by Form" is now "Held from a Role to Emotion, Facing Routines Round Form". No two terms of a System have the same name.
- **Descriptions.** Each term is now also said by its partition, by the smaller term in each of its circles, by its orbit, and by how many histories lead to it.

## What is certain and what is not

The points, the arrows, the faces and the numbers are certain: they need only the nestings. That circles are put in at random is a choice, the plainest one there is, and not a claim about how anything comes to be. Nor does Campbell say so. What a name or a centre means is a reading, as on the other pages.

## Making it again

```bash
python3 -m torch_nnn.polygraph                # the counts and the weights
python3 -m torch_nnn.polygraph 5+5 529 T8     # a partition, a Matula number or a code
python3 -m torch_nnn.polygraph --page         # this page, docs/polygraph/system1.md to system10.md, and data.js
```
