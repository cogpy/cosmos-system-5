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

## Running it

```bash
npm run system6:terms    # list all 48 terms, what runs each, and what each bridge joins
npm run system6:up       # start the 48 units and the gateway
npm run system6:down
```

`docker-compose.yml` is unchanged and is the open copy. `docker-compose.system6.yml` is generated: change `cognitive-core/shared-libraries/src/system6.ts` or `tools/system6.ts`, then run `npm run system6:compose`.

## What is fact and what is convention

- **Fact:** the counts, the three kinds, the 8 numbers, and the inputs of each bridge. `tests/system6.test.ts` checks them.
- **Convention:** which System 4 term goes to which triad and dimension, and which end of a dimension is open. The services already form 3 triads × 3 dimensions × 2 ends = 9 × 2; the terms are assigned in ascending order.
- **Limit:** reflected work really runs twice. If a service gains real side effects, such as sending email, its closed twin will repeat them.
- **Limit:** the copies do not share state. Work that refers to an id the open copy generated, such as a plan or backup id, fails in the closed copy, and that pair stays unmatched until the next work.
- **Limit:** signals are sent once. If a unit is down, that task is lost to its bridges.
- **Limit:** in each copy, 8 of the 18 services are not an input of any bridge. Which 8 follows from the convention above.
