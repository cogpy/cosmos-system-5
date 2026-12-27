# The terms on the simplex

System n has n centres. Put them on the corners of a simplex, and every set of centres is one of its faces, from the void with no corners to the whole with all of them:

| System | n | v | e | f | c | h | t | m | Named | Shape |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 0 | 1 |  |  |  |  |  |  |  | 0-void | the void |
| 1 | 1 | 1 |  |  |  |  |  |  | 1-nest | a point |
| 2 | 1 | 2 | 1 |  |  |  |  |  | 2-vert | a dipole |
| 3 | 1 | 3 | 3 | 1 |  |  |  |  | 3-edge | a trigon |
| 4 | 1 | 4 | 6 | 4 | 1 |  |  |  | 4-face | a tetrahedron |
| 5 | 1 | 5 | 10 | 10 | 5 | 1 |  |  | 5-cell | a pentachoron |
| 6 | 1 | 6 | 15 | 20 | 15 | 6 | 1 |  | 6-hype | a hexatheron |
| 7 | 1 | 7 | 21 | 35 | 35 | 21 | 7 | 1 | 7-meta | a heptametron |

System n is bounded by n faces, and each of those is the shape of the System before: a tetrahedron by 4 triangles, a pentachoron by 5 tetrahedra. From System 2 to System 6 the names count them. So every System is made of the ones below it, sharing their faces, and this page uses that to define the terms.

## Each centre holds a face

A centre holds itself and everything inside it. That is a set of centres, so it is a face, and **a term is a choice of one face for each centre**. Any two of them are nested or have nothing in common.

![The nine terms of System 4 on tetrahedra](figures/term-faces.svg)

| Term | v e f c | Which face each centre holds |
|---|---|---|
| **T9** Universal Hierarchy | 1 1 1 1 | Form holds the whole. Routine holds the face it makes with Idea and Knowledge. Knowledge holds the edge to Idea. Idea holds only itself. |
| **T8** Balanced Response | 2 1 0 1 | Knowledge holds the whole. Routine holds the edge to Form. Idea and Form hold only themselves. |
| **T7** Quantized Memory | 2 0 1 1 | Idea holds the whole. Knowledge holds the face it makes with Routine and Form. Routine and Form hold only themselves. |
| **T6** Corporeal Body | 3 0 0 1 | Form holds the whole. Idea, Knowledge and Routine hold only themselves. |
| **T5** Physical Action | 2 1 1 0 | Routine holds the face it makes with Idea and Knowledge. Knowledge holds the edge to Idea. Idea and Form hold only themselves. |
| **T4** Organized Input | 3 0 1 0 | Routine holds the face it makes with Idea and Knowledge. Idea, Knowledge and Form hold only themselves. |
| **T3** Idea Transference | 2 2 0 0 | Knowledge holds the edge to Idea. Routine holds the edge to Form. Idea and Form hold only themselves. |
| **T2** Idea Creation | 3 1 0 0 | Routine holds the edge to Form. Idea, Knowledge and Form hold only themselves. |
| **T1** Perception of Need | 4 0 0 0 | Idea, Knowledge, Routine and Form hold only themselves. |

The second column counts the centres that hold a vertex, an edge, a face and the cell. It is different for all nine terms. These are the expressive forms. In the regenerative mode Idea and Knowledge change places.

The kinds can be read from the faces. A term is closed when one centre holds the whole. Otherwise the outermost faces divide the corners between them, and it is open if one of those is a single corner and a bridge if none is.

## Edges and triangles are enough

An edge joins two centres. There a term says one of three things: the first is inside the second, the second is inside the first, or they are apart. These are the terms of System 2, the first of them in both directions.

A triangle joins three centres, and not every set of marks on its edges makes sense. If a is inside b and b is inside c, then a must be inside c. Of the 27 ways to mark a triangle 16 are allowed, and those are the numbered terms of System 3.

> **Marks on the edges make a term exactly when every triangle is a term of System 3.** Tetrahedra and larger faces add no rule of their own.

The reason is that "inside" has only three rules, and none of them speaks of more than three centres:

1. Two centres are not each inside the other.
2. What is inside something inside c is inside c.
3. If a is inside both b and c, then one of b and c is inside the other.

The numbers agree:

| System | Edges | Ways to mark them | With every triangle allowed | Numbered terms |
|---:|---:|---:|---:|---:|
| 3 | 3 | 27 | 16 | 16 |
| 4 | 6 | 729 | 125 | 125 |
| 5 | 10 | 59,049 | 1,296 | 1,296 |

So vertices, edges and triangles carry the whole of every System, and System 3 is the last one with anything new to say about what a term is.

## Each System from the one below

Rub out one centre and leave what it held where it stood. What remains is a term of the System below, on the face opposite that centre. A System 4 term has four of these:

| Term | Discretion (1) | Means (2) | Goal (3) | Consequence (4) |
|---|---:|---:|---:|---:|
| T9 Universal Hierarchy | 4 |  |  |  |
| T8 Balanced Response | 1 | 1 | 2 |  |
| T7 Quantized Memory | 2 |  | 2 |  |
| T6 Corporeal Body |  |  | 3 | 1 |
| T5 Physical Action | 1 | 3 |  |  |
| T4 Organized Input |  | 2 | 1 | 1 |
| T3 Idea Transference |  | 4 |  |  |
| T2 Idea Creation |  | 2 |  | 2 |
| T1 Perception of Need |  |  |  | 4 |

**These smaller terms identify the term.** From System 3 to System 8, no two terms have the same ones. That is checked for each of those Systems, not proved for all. From System 4 on it is enough to know which smaller terms appear, without how often. It fails only in System 2, where both terms leave a single centre on each corner.

Counting faces does nearly as well, but not quite. In System 5 5T4-2 and 5T5-3 have the same counts, and in System 6 four pairs do: 6T4-2-1 and 6T5-3-1; 6T4-3-2 and 6T5-3-3; 6T6-3-2 and 6T8-3-3; 6T7-3-2 and 6T9-3-3. Their faces tell them apart: 5T4-2 has T3 ×2, T2, T4 ×2, and 5T5-3 has T5 ×2, T2 ×3.

**The shapes carry over and the names do not.** Campbell calls Terms 1 to 4 of System 3 discretion, means, goal and consequence. In System 4 he calls Term 3 the goal, but all four of its faces are the means. So a face shows how a term is built from smaller ones. It does not show what the term is for.

## The cube

Write a face as n marks, one for each corner, on or off. There are 2ⁿ patterns, the corners of an n-cube. For System 6 that is 1 + 6 + 15 + 20 + 15 + 6 + 1 = 64. A centre joining a face turns one mark on, which is a step along one side of the cube. There are n · 2ⁿ⁻¹ such steps, 192 for System 6.

**A term picks one step in each of the n directions:** for every centre, from what it holds without itself to what it holds with itself.

**A flip swaps one step for the opposite one,** on the far side of the cube with every mark reversed. The other centres keep theirs. This is why the flips of [`FLIPS.md`](FLIPS.md) come back after two turns, and why a flip trades a vertex for the whole, and an edge for a face with one corner fewer than the whole: the two always have n + 1 corners between them and share only the centre that turns.

The DNA 384 table has the same frame: 64 conditions of six marks and 192 pairs that differ in one. That makes a term of System 6 a choice of six of its pairs, one for each mark. It is a match of structure. It does not say what a codon has to do with a term.

## Systems 5 to 9

`python3 -m torch_nnn.faces 6T4-2-2` defines any term of Systems 4 to 10 in the same way. All of them are written out for [System 7](SYSTEM7_TERMS.md), [System 8](SYSTEM8_TERMS.md), [System 9](SYSTEM9_TERMS.md) and [System 10](SYSTEM10_TERMS.md). For System 5:

| Term | v e f c h | Which face each centre holds |
|---|---|---|
| **5T9-1** Primary Universal Term, Universal Hierarchy | 1 1 1 1 1 | Behavioral Form holds the whole. Routines holds the cell it makes with Host Idea, Conscious Knowledge and Emotional Knowledge. Emotional Knowledge holds the face it makes with Host Idea and Conscious Knowledge. Conscious Knowledge holds the edge to Host Idea. Host Idea holds only itself. |
| **5T8-1** Balanced Response Across Emotional Knowledge | 2 1 0 1 1 | Behavioral Form holds the whole. Conscious Knowledge holds the cell it makes with Host Idea, Emotional Knowledge and Routines. Emotional Knowledge holds the edge to Routines. Host Idea and Routines hold only themselves. |
| **5T7-1** Quantized Memory of Emotional Routines | 2 0 1 1 1 | Behavioral Form holds the whole. Host Idea holds the cell it makes with Conscious Knowledge, Emotional Knowledge and Routines. Conscious Knowledge holds the face it makes with Emotional Knowledge and Routines. Emotional Knowledge and Routines hold only themselves. |
| **5T6-1** Corporeal Body, Mind and Emotion Within Routines | 3 0 0 1 1 | Behavioral Form holds the whole. Routines holds the cell it makes with Host Idea, Conscious Knowledge and Emotional Knowledge. Host Idea, Conscious Knowledge and Emotional Knowledge hold only themselves. |
| **5T5-1** Physical Action, Host Intention Fueled by Emotion | 2 1 1 0 1 | Behavioral Form holds the whole. Emotional Knowledge holds the face it makes with Host Idea and Conscious Knowledge. Conscious Knowledge holds the edge to Host Idea. Host Idea and Routines hold only themselves. |
| **5T4-1** Organized Input, Emotional Sense of Routines | 3 0 1 0 1 | Behavioral Form holds the whole. Emotional Knowledge holds the face it makes with Host Idea and Conscious Knowledge. Host Idea, Conscious Knowledge and Routines hold only themselves. |
| **5T3-1** Idea Transference Between Conscious and Emotional Knowledge | 2 2 0 0 1 | Behavioral Form holds the whole. Conscious Knowledge holds the edge to Host Idea. Emotional Knowledge holds the edge to Routines. Host Idea and Routines hold only themselves. |
| **5T2-1** Idea Creation from an Emotional Routine | 3 1 0 0 1 | Behavioral Form holds the whole. Emotional Knowledge holds the edge to Routines. Host Idea, Conscious Knowledge and Routines hold only themselves. |
| **5T1-1** The Field of Perception As A Social Market Place | 4 0 0 0 1 | Behavioral Form holds the whole. Host Idea, Conscious Knowledge, Emotional Knowledge and Routines hold only themselves. |
| **5T1-2** Virtual Assessment of Need, Sympathetic Perception of Response Capacity | 4 1 0 0 0 | Routines holds the edge to Behavioral Form. Host Idea, Conscious Knowledge, Emotional Knowledge and Behavioral Form hold only themselves. |
| **5T4-2** Goal Transfer, Organized Input Drawing on Physical Resources | 3 1 1 0 0 | Emotional Knowledge holds the face it makes with Host Idea and Conscious Knowledge. Routines holds the edge to Behavioral Form. Host Idea, Conscious Knowledge and Behavioral Form hold only themselves. |
| **5T5-2** Discretion Transfer, Physical Action Drawing on Physical Resources | 2 2 1 0 0 | Emotional Knowledge holds the face it makes with Host Idea and Conscious Knowledge. Conscious Knowledge holds the edge to Host Idea. Routines holds the edge to Behavioral Form. Host Idea and Behavioral Form hold only themselves. |
| **5T1-3** Virtual Intuitive Vision | 5 0 0 0 0 | Host Idea, Conscious Knowledge, Emotional Knowledge, Routines and Behavioral Form hold only themselves. |
| **5T3-3** Idea Transference, Held Against Form | 3 2 0 0 0 | Conscious Knowledge holds the edge to Host Idea. Emotional Knowledge holds the edge to Routines. Host Idea, Routines and Behavioral Form hold only themselves. |
| **5T4-3** Organized Input, Shared Between Routine and Form | 4 0 1 0 0 | Emotional Knowledge holds the face it makes with Host Idea and Conscious Knowledge. Host Idea, Conscious Knowledge, Routines and Behavioral Form hold only themselves. |
| **5T5-3** Physical Action, Intention Reaching Form | 3 1 1 0 0 | Emotional Knowledge holds the face it makes with Host Idea and Conscious Knowledge. Conscious Knowledge holds the edge to Host Idea. Host Idea, Routines and Behavioral Form hold only themselves. |
| **5T6-3** Corporeal Body, Answered by Form | 4 0 0 1 0 | Routines holds the cell it makes with Host Idea, Conscious Knowledge and Emotional Knowledge. Host Idea, Conscious Knowledge, Emotional Knowledge and Behavioral Form hold only themselves. |
| **5T7-3** Quantized Memory, Called Up by Form | 3 0 1 1 0 | Host Idea holds the cell it makes with Conscious Knowledge, Emotional Knowledge and Routines. Conscious Knowledge holds the face it makes with Emotional Knowledge and Routines. Emotional Knowledge, Routines and Behavioral Form hold only themselves. |
| **5T8-3** Balanced Response, Answered by Form | 3 1 0 1 0 | Conscious Knowledge holds the cell it makes with Host Idea, Emotional Knowledge and Routines. Emotional Knowledge holds the edge to Routines. Host Idea, Routines and Behavioral Form hold only themselves. |
| **5T9-3** Universal Hierarchy, Answered by Form | 2 1 1 1 0 | Routines holds the cell it makes with Host Idea, Conscious Knowledge and Emotional Knowledge. Emotional Knowledge holds the face it makes with Host Idea and Conscious Knowledge. Conscious Knowledge holds the edge to Host Idea. Host Idea and Behavioral Form hold only themselves. |
