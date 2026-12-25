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

**Firing.** A bridge has one slot per input. When every slot is full it fires: it records the joined payloads, empties the slots and starts the next cycle. If one copy is missing, it waits.

| Endpoint | Purpose |
|----------|---------|
| `POST /signal` `{"from": 36, "payload": …}` | Fill one slot |
| `POST /sync` | Fill the slots with each input's `/health`; runs every 15 s in Docker |
| `GET /state` | Cycle count, inputs still missing, last join |
| `GET /health` | `degraded` while an input fails to answer |

Through the gateway these are at `/bridges/<term>/…`.

**Isolation.** The closed copy sits on a Docker network with no route out. Only the 8 bridges are on both networks, so nothing else can reach it.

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
- **Limit:** the services do not send signals to bridges themselves yet. Until they do, bridges run on `/sync`.
- **Limit:** in each copy, 8 of the 18 services are not an input of any bridge. Which 8 follows from the convention above.
