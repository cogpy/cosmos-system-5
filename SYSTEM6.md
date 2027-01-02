# System 6: two System 5s and the bridges between them

System 6 runs System 5 twice, once **open** and once **closed**, and joins the two copies with 8 **bridges**.

```
48 terms = 20 open + 20 closed + 8 bridges
         = 36 services + 12 bridge services
```

## The arithmetic

Each term is a rooted tree, named by its Matula number (see `torch_nnn/matula.py`): a leaf is 1, and a root with children a, b, c is prime(a) × prime(b) × prime(c). That turns the three kinds of term into three kinds of number:

| Kind | The root has | Number is | From System 5 term x |
|------|--------------|-----------|----------------------|
| Open | a leaf child | even | 2x |
| Closed | exactly one child | prime | the x-th prime |
| Bridge | neither | odd composite | not reachable from one term |

The 8 bridges are 25, 27, 33, 35, 39, 49, 51 and 57.

The same split holds one level down: System 5 is 9 + 9 + 2. Its 18 services are the 9 + 9, and the 2 are bridges 15 and 21, which had no service before. Each copy now runs both, which gives 4 inner bridges and 12 in total.

## What a bridge does

**Inputs.** Remove one leaf from a bridge in every possible way. The shapes that remain are its inputs, and it takes each one from both copies. For example 27 leaves only 18, so it joins 36 (open) and 61 (closed): the two `processing-director` services.

**Signals.** Work travels like this:

1. An open service finishes some work and signals its bridges with the task and the result.
2. The bridge **reflects** the task to the closed twin, which repeats it and signals back.
3. The bridge matches the two results by task id. When every pair is matched it fires: it records the joined results, starts the next cycle, and signals the bridges above it.

| Bridge | Fires when |
|--------|------------|
| Between the copies (8) | every open input is matched by its closed twin's result for the same task |
| Inside the open copy (30, 42) | every input has done some work |
| Inside the closed copy (47, 73) | every part of the task reflected from its open twin (30 or 42) is done |

So when inner bridge 30 fires, bridge 25 reflects that join to 47, which hands each part to the closed services and fires in turn; then 25 fires.

Reads (`GET_…`, `…_STATUS`) and work that fails are not signalled. Several bridges may reflect the same task, but a closed service does it once.

**Reading a bridge.** Through the gateway, `GET /bridges/<term>/state` gives the cycle count, the inputs it is waiting for and the last join. `GET /bridges/<term>/health` is `degraded` while an input does not answer, checked every 15 s.

**Isolation.** The closed copy sits on a Docker network with no route out. Only the 8 bridges are on both networks, and the gateway refuses anything but reads on `/bridges`, so the closed copy only ever does work that an open service has already completed.

## The clock

The running system follows Campbell's System 4 cycle: 12 stages of one second. Five sets of centres move at once. Three *particular* sets walk 8 5 7 1 4 2, four stages apart, and two *universal* sets repeat every four stages:

| Stage | O | X | I | II | III |
|---|---|---|---|---|---|
| 1 | 9E | 3 | 8E | 7R | 4E |
| 2 | 9E | 6 | 5E | 1R | 2E |
| 3 | 8R | 6 | 7E | 4R | 8E |
| 4 | 8R | 2E | 1E | 2R | 5R |

E is the expressive mode and R the regenerative. The sets rotate places every four stages, so stages 5 and 9 repeat stage 1 with I, II and III exchanged.

**Whose turn it is.** He calls the open enneagram expressive and the closed one regenerative. So 5E is the turn of 5S (autonomic) and 5R the turn of 5O (somatic): the two triads take turns. He gives 3 and 6 no mode, so both cerebral copies of 3, 6 and 9 move together. Every service has a turn at least once in four stages.

**What the clock does.** A service still works and replies at once. Only its *signal* waits for its turn, at most four stages, so the bridges fire on the beat. Bridges have no turn of their own.

There is no clock service. Each unit reads the stage from the time of day, so all units and both hosts agree as long as their system clocks do. `CLOCK_STAGE_MS` sets the length of a stage; unset, signals go out at once.

- `GET /clock` on the gateway: the stage, the five sets, and whose turn it is
- `npm run system6:clock`: all 12 stages

The particular sets are as printed in *Fisherman's Guide*, Fig. 33, and the universal ones follow pp. 215 to 225, where X is always expressive at stage 4.

## Two hosts

Alone, a host mirrors itself. With two, each host's closed copy mirrors the **other** host's open copy, so it becomes a private model of someone else:

```
host a:  open(a)  --\ /--  open(b)  :host b
                    X
         closed(a) / \  closed(b)      closed(b) repeats what a did, and the reverse
```

A bridge between the copies then belongs to the observer. In host b, bridge 27 joins what a's `processing-director` did with what b's own closed one made of it.

Only one kind of link crosses between hosts: an open unit signalling a bridge between the copies. Both open copies share a network, because what they do is visible. Each closed copy has a sealed network of its own, so no host can see the other's model of it.

This is set by `SYSTEM6_HOST` (`a` or `b`) and `SYSTEM6_PEER` (whose open copy to mirror).

## The algebra

`torch_nnn/algebra.py` derives the structure from one equation. With T(x) counting rooted trees by nodes:

| What | Formula |
|------|---------|
| Bridges | B = (1 − 2x)·T − x + x² |
| Free trees (Otter) | T − ½[T(x)² − T(x²)] |
| Symmetries of term m | \|Aut(m)\| = ∏ v_p(m)! · \|Aut(branch p)\|^v_p(m), over the primes p of m |

- **Why open and closed are equal:** in a free tree, closed rootings are the orbits of its leaves and open rootings are the orbits of the leaves' neighbors. Leaves that share a neighbor can be swapped, so the orbits match one to one.
- **Why the terms fall into free trees:** turn a circle inside out, p(a) · b → a · p(b), and a term becomes another rooting of the same free tree. Flips join the 48 terms of System 6 into 11 groups. This is the move Campbell calls a perceptual transposition: see [`docs/FLIPS.md`](docs/FLIPS.md).
- **Self and other:** Otter's T(x)² − T(x²) counts edges whose two sides differ. T(x²) is the case where both sides are the same tree.
- **Terms are nested partitions:** a System n term is a partition of n whose parts are partitioned again, all the way down. Cut off at depth 1 only the integer n is left; at depth 2, the ordinary partitions of n. The kind of a term shows in its top partition alone: closed is [n], open has a part 1, a bridge has neither.
- **Where System 5 departs:** the counts 1, 1, 2, 4, 9 are also the Motzkin numbers. The next Motzkin number is 21, but System 5 has 20.

### The simplex

`torch_nnn/simplex.py` puts the n centres of System n on the n corners of a simplex: a line, a triangle, a tetrahedron, a pentachoron. A term splits the corners into groups. A bridge splits them into opposite faces with no corner left alone: 2+2 in System 4, 3+2 in System 5, and 4+2, 3+3 or 2+2+2 in System 6.

In System 4 the six particular terms are the six edges of the tetrahedron:

| | Condition mod 9 | On the tetrahedron |
|---|---|---|
| Di-mension | {u, −u} | two opposite edges (3) |
| Tri-mension | product +1 | the three edges at a corner (4) |
| Tri-mension | product −1 | the three edges round a face (4) |

**What each centre holds.** A centre with everything inside it is a face of the simplex, so a term is a choice of one face for each centre. [`docs/FACES.md`](docs/FACES.md) defines every term this way. Marks on the edges and a check on the triangles are enough: no System after the third adds a rule.

Campbell's Form {1, 2, 5} is a corner and Emptiness {4, 7, 8} is the face opposite. The 142857 cycle turns about that axis, so his three Particular sets, four stages apart, always fill one of the two in turn.

### The enneagram for any n

`torch_nnn/ngram.py` follows Sigurd Andersen's "second-power N-Grams": n² points on a circle, of which n stay still and n² − n move. The still ones are the multiples of n. The moving ones are the repeating digits of division by m = n² − n + 1 in base n² + 1.

| n | Points | Still + moving | m |
|---|---|---|---|
| 3 | 9, System 4 | 3 + 6 | 7 |
| 7 | 49, the count of Pattern Dynamics | 7 + 42 | 43 |

- **Sixes:** one step multiplies the remainder by n, and n³ = −1 mod m, so points move in cycles of six. There is one extra cycle of two when n is 2, 5, 8, and so on.
- **In each cycle of six:** three di-mensions, and two tri-mensions whose remainders add to zero mod m.
- **In System 4** those two are Form and Emptiness. Hands an even number of steps apart always share a tri-mension, which is why the three Particular sets always fill one of the two.

**One step is a 60° turn.** Laid out flat, the moving points are two triangles, one for each kind of tri-mension, and each step turns the whole figure by 60°. For n = 3 this is two interlocked tetrahedra seen corner-on, as on the cover of Andersen's book: the six points where their edges cross are the six terms. (When n is 2, 5, 8, and so on, the extra cycle of two sits at the centre.)

![7, 43 and 253 as figures that turn in sixes](docs/figures/turning-stars.svg)

| | Centre + groups of six | |
|---|---|---|
| 7 | 1 + 6·1 | the points of System 4 that move, with a centre |
| 43 | 1 + 6·7 | the points of the 49-point figure that move, with a centre |
| 253 | 1 + 6·42 | the seventh star number, and the count of *A Pattern Language* |

![The enneagram for 9 and for 49 points](docs/figures/enneagram-49.svg)

**The dotted polygon decides the order.** The still points are the corners of a triangle for n = 3, a square for n = 4, and so on. Number its sides from 0. A point on side g, s places along, goes next to side s, place s − g. If s is not bigger than g, its mirror image n² − p does so instead. So the place on one side names the side to go to next, and side and place are the point's two digits in base n.

![The dotted triangle, square and pentagon, and the rings they become when laid flat](docs/figures/dotted-polygon.svg)

The sides also put the cycles in order. Andersen's first, second and third series are the cycles first met on sides 0, 1 and 2. Side k has n − 2 − 3k of them, for any k, which carries his formulas past the three he gives. Laid flat, each side is one ring of the triangle, from the outside in.

A polygon with n sides is also the outline of a simplex with n corners seen flat: the square is a tetrahedron seen edge-on. The rule uses only the polygon, so for the simplex this is a match of shape.

**The points are a matrix.** Number the sides from 1 instead. Every moving point is a move from the side it stands on to a different one, and all n² − n moves occur once. So the n² points fill an n by n matrix: the still points are the diagonal, a side with itself, and the moving ones are everything else. For n = 3 the diagonal is Campbell's universal Terms 3, 6 and 9, and the rest are his particular Terms 1 4 2 8 5 7. The next side is always this side less the last one, on a clock of n + 1 hours, and that is why every cycle closes in six.

For n = 7 the matrix is the chart of Pattern Dynamics. [`docs/SEVEN_OPERATIONS.md`](docs/SEVEN_OPERATIONS.md) has its 7 universal and 42 particular patterns, their cycles, and how far its seven aspects fit the seven operations that make rooted trees.

The 49 and the 253 are matches of counts. Which pattern stands on which point is not settled, and the star's own division (127 + 126) is not Alexander's (94 + 110 + 49).

**Alexander's sequences as terms.** His 253 patterns come in 36 sequences, and each pattern names larger ones that it helps to complete. Put each inside the nearest of these and every sequence is a term. [`docs/APL_TERMS.md`](docs/APL_TERMS.md) gives all 36, and which parts of the result the links settle: 17 sequences are closed whatever the choice, against 6 on average when the same patterns are cut into the same lengths at random.

### Why it repeats every third System

Campbell's Figure 43 calls System 4 an enneagram, System 5 two enneagrams, System 6 a primary activity of enneagrams and System 7 an "enneagram of enneagrams". `torch_nnn/proliferation.py` builds these and counts them.

There are three moves: **O** puts a term inside one more circle, **S** sets a lone centre beside it, and **X** puts it inside a circle with `(())` beside that. Three letters of O and S, or one X, add three centres. That makes 2³ + 1 = 9 moves. On a single centre they give exactly the nine terms of System 4. On those nine terms they give 81 terms of System 7, and so on, one turn every three Systems.

| System | Enneagrams | Terms reached | All terms | Left over |
|---|---|---|---|---|
| 4 | 1 | 9 | 9 | 0 |
| 5 | 2 | 18 | 20 | 2 |
| 6 | 4 | 36 | 48 | 12 |
| 7 | 9 | 81 | 115 | 34 |
| 8 | 2 × 9 | 162 | 286 | 124 |
| 9 | 4 × 9 | 324 | 719 | 395 |
| 10 | 9 × 9 | 729 | 1842 | 1113 |

The enneagrams never overlap, but only System 4 is all enneagram. The two terms left over in System 5 are bridges, `((()()) (()))` and `(((())) (()))`. After that, a term left over is O or S of one left over in the System before, or a new bridge.

### The 20 terms of System 5

[`docs/SYSTEM5_TERMS.md`](docs/SYSTEM5_TERMS.md) gives every System 5 term a code, a name, its two drawings and its relations. Campbell drew four of them. The others are worked out from those four and from his System 4.

`torch_nnn/interfaces.py` works out which centres face each other in a nesting, and so which relational wholes (R) and projections (P) it has. `tools/term_diagrams.py` draws any System 2 to 10 term in his style.

The labels used elsewhere on this page translate like this: `4O` is 5T4-1, with (5) round Term 4, and `4S` is 5T4-3, with (5) apart. The exception is `2S`. Its nesting is the one Campbell drew as T1-2. The two bridges `X1` and `X2` are 5T4-2 and 5T5-2.

### The 48 terms of System 6

[`docs/SYSTEM6_TERMS.md`](docs/SYSTEM6_TERMS.md) does the same for System 6. Campbell drew none of these, so nothing on that page could be checked against him. The 48 nestings are certain. The numbers, names, relations and drawings are carried on from System 5.

A code is a System 5 code with one more number for where Form(6) is. 6T4-2-2 is 5T4-2 with (6) inside Routines(5), and runs as `bridge-35`.

The same code finds a term everywhere:

| Where | What to look for |
|---|---|
| `docs/figures/system6/6T4-2-2.svg` | its two drawings |
| `npm run system6:terms` | the unit that runs it |
| `GET /term` on a service, `GET /info` on a bridge | which term the running unit is |
| `a/35/about` in the [file tree](#as-files) | the same, as a file |
| `atomspace/system6_terms.scm` | `has-term-code` and `has-term-name` on `matula:35` |

`python3 -m torch_nnn.system6_terms --ts` writes the table the services read. The Matula numbers and unit names are as before.

### The 115 terms of System 7

[`docs/SYSTEM7_TERMS.md`](docs/SYSTEM7_TERMS.md) carries the same rule one System further, and it reaches all 115 nestings with nothing added. Each has a code, a definition by the faces of the simplex, the System 6 terms on those faces, and the terms one flip away. Nine more pages, one for each family, have the drawings and relations of every term. The services do not use these terms. The new centre, Virtual Knowledge, breaks out at 2 and pushes the others down.

### The 286 terms of System 8

[`docs/SYSTEM8_TERMS.md`](docs/SYSTEM8_TERMS.md) does the same for System 8. Here the rule falls four terms short, and two more places for Form are needed, both in a branch that Routines is not in. Virtual Knowledge divides into Civic and Role. Nine more pages have the drawings and relations of every term.

### The 719 terms of System 9

[`docs/SYSTEM9_TERMS.md`](docs/SYSTEM9_TERMS.md) has them on nine pages, one for each family, and 27 more with the drawings and relations of every term. The rule of System 8 reaches them all. The new centre is Creative Knowledge, above Civic and Role.

[`docs/WORLD_AXIS.md`](docs/WORLD_AXIS.md) reads the System 9 terms as forms of the world axis, by the numbered motifs of M. A. van der Sluijs, and says what that does not show. [`docs/ARCHETYPES.md`](docs/ARCHETYPES.md) gives each of the 719 a name in the same images: 433 particular ones, and 286 universal ones named after what they hold. [`docs/APL_WORLD.md`](docs/APL_WORLD.md) gives each of Alexander's 253 patterns one of the 719 for its own, by its links, and compares that with chance.

### The 1,842 terms of System 10

[`docs/SYSTEM10_TERMS.md`](docs/SYSTEM10_TERMS.md) has them on nine pages, one for each family, and 63 more with the drawings and relations of every term. The new centre is Archetypal Knowledge, a third type after Knowledge and Virtual Knowledge. One term, two equal branches facing each other, needs a seventh place for Form, and with it the rule reaches all of System 11 too.

### All ten Systems as one polygraph

[docs/POLYGRAPH.md](docs/POLYGRAPH.md) joins each System to the next with the chance of every step. Put one more circle into any space of a term, each as likely as the next, and every term has an exact share of the n! ways to get there. Partitions (A000041) and orbits (A000055) then grow by themselves in the same way, so each term can be found under both: 138 partitions, 3,046 terms and 435 orbits.

[docs/CROSSINGS.md](docs/CROSSINGS.md) adds circles that cross. A circle on a wall is a door between two terms of one System, and the doors join them all. It compares this with what Campbell calls coalesced.

Open [`docs/polygraph/index.html`](docs/polygraph/index.html) in a browser to see it and follow any of them from System 1 to 10. Each orbit has one term whose Matula number is lower than that of any flip of it, and is called by that number. The names of Systems 6 to 10 were made shorter with what this shows, in `torch_nnn/term_names.py`.

### Looking a term up

Open [`docs/atlas/index.html`](docs/atlas/index.html) from a checkout in a browser. It has every term of Systems 4 to 10 on one page, 3,039 in all, and needs no server. Find a term by its code, its image from the myths, its Matula number, its partition (`4+4`), its orbit (`orbit 209`), words from its name or description, or its nesting, typed in any order and with or without numbers. From a term you can step to those one flip away, to the smaller ones on its faces, and to the larger ones it is a face of.

`torch_nnn/atlas.py` writes the data the page reads. With `--site` it puts the page and its drawings in a folder, ready for a web server.

### As atoms

`atomspace/system6_terms.scm` holds the 48 terms as OpenCog Atomese, 533 links in all. Each term is a `ConceptNode "matula:<M>"` with its Matula number, bracket form, prime exponents, the partition its branches make, the free tree it belongs to, and its code and name.

The atoms count the root as a node, which Campbell does not count as a centre. So System 6 is `system-order-7`, and `system-order-6` is System 5. `python3 -m torch_nnn.atomese <n>` writes any System.

`flips-to` links say what each term becomes when one of its circles is turned inside out. There are 37 flips, each written both ways. `atomspace/flips.scm` loads the terms and answers questions about them:

```scheme
(load "atomspace/flips.scm")
(flips-from "6T4-2-2")             ; ("6T7-3-2" "6T9-3-3")
(flip-path "6T9-3-1" "6T4-2-2")    ; ("6T9-3-1" "6T9-3-3" "6T4-2-2")
(flip-path "6T4-2-2" "6T1-3-1")    ; #f, since they are in different free trees
```

Both files have been loaded into an AtomSpace built from the source of December 2026. That version no longer has truth values, so the terms are written without them. The answers for all 48 terms, and for every pair of terms, agree with `torch_nnn/flips.py`.

`atomspace/apl_terms.scm` joins Alexander's 36 sequences to their terms, and `atomspace/apl.scm` asks about them. See [`docs/APL_TERMS.md`](docs/APL_TERMS.md).

```bash
python3 -m torch_nnn.algebra                    # table of Systems 2 to 9
python3 -m torch_nnn.flips                      # turning circles inside out, and the groups it makes
python3 -m torch_nnn.simplex                    # bridges as splits, and the tetrahedron
python3 -m torch_nnn.faces 6T4-2-2              # what each centre of a term holds; no code gives System 4
python3 -m torch_nnn.ngram                      # the enneagram for n = 2 to 8
python3 -m torch_nnn.operations                 # the seven operations that make the terms, and their 49 laws
python3 -m torch_nnn.pattern_fit                # how well Pattern Dynamics fits them
python3 -m torch_nnn.apl                        # the 36 sequences of A Pattern Language as terms
python3 -m torch_nnn.proliferation              # enneagrams of enneagrams, Systems 4 to 10
python3 -m torch_nnn.system5_terms 5T1-2        # what a System 5 term does; no code gives all 20
python3 -m torch_nnn.system6_terms 6T4-2-2      # the same for System 6
python3 -m torch_nnn.system7_terms 7T4-2-2-1    # a System 7 term, with its faces and flips
python3 -m torch_nnn.system8_terms 8T3-3-3-2-5  # the same for System 8
python3 -m torch_nnn.system9_terms 9T9-1-1-1-1-1  # and for System 9
python3 -m torch_nnn.system10_terms 10T3-1-3-2-4-2-7  # and for System 10
python3 -m torch_nnn.world_axis 9T6-1-1-1-1-1   # a term as a form of the world axis
python3 -m torch_nnn.archetypes Three Crescents # a System 9 term by its name from the myths, or by its code
python3 tools/term_diagrams.py                  # redraw the System 4 to 10 terms
python3 -m torch_nnn.polygraph 5+5 529 T8       # a partition, a Matula number or a code, with the chances
python3 -m torch_nnn.polygraph --page           # docs/POLYGRAPH.md and docs/polygraph
python3 -m torch_nnn.crossings T4 T3            # the doors of a term, where one circle can go through one wall
python3 -m torch_nnn.atlas                      # after a change to any term, the data of docs/atlas
python3 tools/term_diagrams.py '((1)2)(3)(4)'   # draw any term up to System 10
python3 tools/operations_figure.py              # redraw the two charts of Pattern Dynamics
python3 tools/ngram_figures.py                  # redraw the three enneagram figures
python3 tools/apl_figure.py                     # redraw the 36 sequences
python3 tools/flips_figure.py                   # redraw the flips and their groups
python3 tools/faces_figure.py                   # redraw the nine terms on tetrahedra
python3 tools/axis_figure.py                    # redraw the world-axis forms
python3 tools/crossings_figure.py               # redraw the doors of System 4
python3 tools/archetypes_figure.py              # redraw the images in the names
python3 tools/city_figure.py                    # redraw the city inside the world
python3 tools/apl_world_figure.py               # redraw Alexander's patterns in it
python3 -m unittest torch_nnn.test_algebra torch_nnn.test_flips torch_nnn.test_faces torch_nnn.test_simplex torch_nnn.test_ngram torch_nnn.test_operations torch_nnn.test_pattern_fit torch_nnn.test_apl torch_nnn.test_atomese torch_nnn.test_proliferation torch_nnn.test_interfaces torch_nnn.test_system6_terms torch_nnn.test_system7_terms torch_nnn.test_system8_terms torch_nnn.test_system9_terms torch_nnn.test_system10_terms torch_nnn.test_world_axis torch_nnn.test_archetypes torch_nnn.test_term_diagrams torch_nnn.test_system8_diagrams torch_nnn.test_system9_diagrams torch_nnn.test_system10_diagrams torch_nnn.test_atlas torch_nnn.test_polygraph torch_nnn.test_crossings torch_nnn.test_city torch_nnn.test_apl_world   # checks against direct enumeration
```

## Running it

```bash
npm run system6:terms    # list all 48 terms, what runs each, and what each bridge joins
npm run system6:up       # start the 48 units and the gateway
npm run system6:down

npm run system6:hosts:up    # two hosts: 96 units, gateways on ports 3000 and 3100
npm run system6:hosts:down
```

### Without containers

```bash
npm run system6:build            # once, and after changing code
npm run system6:ns               # 48 units, gateway on port 3000
npm run system6:ns -- --hosts 2  # two hosts, gateways on ports 3000 and 3100
```

This follows Plan 9: a unit is a directory, `<root>/<host>/<term>`, holding one socket, and each unit has its own namespace containing only the directories it needs. Those are its neighbours in the tree of terms: itself, the bridges that join it and, for a bridge, its inputs. Bridge 27 sees `27`, `36` and `61` and nothing else. Its network is empty too, so there is no address to try. For everything but the closed units and the 8 bridges between the copies, the closed copy has no name.

This is stricter than the Docker networks, where every unit of the open copy can reach every other.

It needs Linux; WSL2 is fine, and root is not needed where user namespaces are allowed. The sockets are created under the system's temporary directory, which must be on a Linux file system (in WSL, not `/mnt/c`). Units speak HTTP to each other over their sockets. Hosts on different machines are not yet joined.

Namespaces keep well-behaved units apart. They do not limit memory or contain hostile code.

### As files

`system6:ns` also serves the running system as a read-only file tree over 9P2000, the protocol of Plan 9 and Inferno, on port 5640:

```
clock                 the stage, the five sets, and whose turn it is
a/27/about            what the unit is
a/27/neighbours       what it can reach
a/27/health           asked of the unit when opened
a/27/state            bridges only, asked when opened
a/27/shape/3/2/1      the term itself, as nested directories
```

In `shape`, an empty directory is a leaf and each name is a subtree's Matula number, so listing it shows the kind: an open term has an empty directory, a closed term has exactly one directory, and a bridge has several, none empty.

The tree holds what the gateways see: 28 units per host. The closed copy is not there, though a bridge's `state` shows the results it joined, as the gateway's does.

| From | Command |
|---|---|
| Linux, with 9P in the kernel | `sudo mount -t 9p -o trans=tcp,port=5640,version=9p2000,ro 127.0.0.1 /mnt/sys6` |
| Inferno | `mount -A tcp!127.0.0.1!5640 /n/sys6` |
| Plan 9 | `srv tcp!<address>!5640 sys6 /n/sys6` |
| plan9port | `9p -a 'tcp!127.0.0.1!5640' read a/27/state` |

There are no passwords, so it listens only on this machine. A QEMU guest with user networking reaches that as `10.0.2.2`. `FILES_ADDRESS=0.0.0.0` opens it to the network: do that only on a network you trust.

### Generated files

`docker-compose.yml` is unchanged and is the open copy. `docker-compose.system6.yml` and `docker-compose.hosts.yml` are generated: change `cognitive-core/shared-libraries/src/system6.ts` or `tools/system6.ts`, then run `npm run system6:compose`.

## Campbell's labels

Each unit in a copy carries Campbell's label for the System 5 term it runs, shown by `npm run system6:terms` and in a bridge's `/info`. `3S` is the open copy of his System 4 term 3 (Transference of Idea), `3O` is the closed copy, and `X1` and `X2` are the two bridges. The 8 bridges between the copies are System 6 terms, which he did not number, so they have no label. Every unit also has a System 6 code and name, which are this project's.

Three triads of six services are two enneagrams of nine terms:

| Triad | Runs | Labels |
|---|---|---|
| Somatic | the closed enneagram | 1O 2O 4O 5O 7O 8O |
| Autonomic | the open enneagram | 1S 2S 4S 5S 7S 8S |
| Cerebral | the universal terms of both | potential 3S 3O, commitment 6S 6O, performance 9S 9O |

Somatic and autonomic services run the term with their own number. Each number occurs in three triads but only twice in System 5, so no assignment can match more than these 12 of 18.

## What is fact and what is convention

- **Fact:** the counts, the three kinds, the 8 numbers, and the inputs of each bridge. `tests/system6.test.ts` checks them.
- **Fact:** the service numbers 1 2 4 5 7 8 are the units mod 9 and the triads [3] [6] [9] are the zero divisors, so the 18 services are {3, 6, 9} × units. A dimension is a pair {u, −u}, and u mod 3 tells its two ends apart: 2, 5, 8 against 1, 4, 7.
- **Fact:** which tree each of Campbell's nine System 4 terms is. Checked against Figs. 34 to 46 of *Fisherman's Guide*.
- **From Campbell:** System 5 is "two enneagrams, one open in an expressive mode, one closed in a regenerative mode", and integrates the somatic and autonomic systems.
- **This project's choice:** that the cerebral triad runs the universal terms 3, 6 and 9, and that its 2, 5, 8 services take the open copies. Campbell gives his conscious mental triad the six particular numbers too, so this follows from fitting 18 services to 18 terms, not from him.
- **Limit:** reflected work really runs twice. If a service gains real side effects, such as sending email, its closed twin will repeat them.
- **Limit:** the copies do not share state. Work that refers to an id the open copy generated, such as a plan or backup id, fails in the closed copy, and that pair stays unmatched until the next work.
- **Limit:** signals are sent once. If a unit is down, that task is lost to its bridges.
- **Limit:** a model of another host repeats what that host was seen to do. It does not predict or compare.
- **Limit:** in each copy, 8 of the 18 services are not an input of any bridge. Which 8 follows from the assignment above.
