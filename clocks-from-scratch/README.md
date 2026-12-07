# Clocks From Scratch

Learn why wall clocks lie across nodes — and how Lamport and vector clocks
restore an order you can check — on a provided integer-tick fabric with a
planted NTP-shaped backward jump.

Syllabus source: [aphyr/distsys-class](../tutorials-reference/distsys-class/)
§ Clocks (Kyle Kingsbury). Stop-here for sibling merge: [`dynamo-paper`](../dynamo-paper/).

## Scope, honestly

Production systems also fight TrueTime, leap smears, and dotted version vectors.
This directory isolates the **ordering ladder**: wall sort fails under skew,
Lamport gives a total order that extends causality, vector clocks leave
concurrent events incomparable, and a total-order tie-break invents rankings
you must not confuse with happens-before.

One mechanism deeply beats nine gestured at.

| File | The mechanism | The thing people get wrong |
|---|---|---|
| `world.py` | Provided: skewed walls, send/recv scenario | — (not an exercise) |
| `wall_order.py` | Sort by per-node wall stamps | Trusting walls across nodes when offsets jump |
| `lamport.py` | Tick / send / `max(local, msg)+1` | On receive: `t = t_msg + 1` without `max` |
| `vector_clock.py` | Increment, merge, compare | Missing keys ≠ 0; scalar `<` on vectors |
| `happen_before.py` | Graph HB vs VC partial order | Equating Lamport total-order `<` with causality |
| `total_order.py` | Lamport + process-id total order | Claiming it preserves causality for concurrent events |
| `capstone.py` | Stamp all; refuse a wall “winner” | Using wall order to elect among concurrent writes |

**10 graded checks.** Mutation table: 8 planted bugs, all must be CAUGHT.

---

## How to use this directory

```bash
cd clocks-from-scratch
python3 check.py            # what to build next
python3 check.py --all      # every step
```

Templates are at the top level. Complete versions are in `solutions/`.
`world.py` is provided — do not rewrite it.

---

## The ladder

### `wall_order.py` — merge the logs by `datetime.now()`

Sort by `(wall, eid)`. On the skew scenario, **Rc sorts before Sb** — a receive
before its send — because node `b`'s wall jumps backward at tick 6.

### `lamport.py` — one integer per process

`tick = local + 1`. Receive: `max(local, msg) + 1`. Message edges always rise.
Concurrent locals (`Lb`, `Lc`) still get comparable numbers.

### `vector_clock.py` — a counter per process

Increment self; on receive merge (pointwise max) then increment. `Lb ∥ Lc`.
Missing keys read as 0.

### `happen_before.py` — two definitions, one answer

Transitive closure of program order ∪ send→recv is ground truth. VC `compare`
must agree. Concurrent pairs include `(Lb, Lc)` and `(La, Lc)`.

### `total_order.py` — the caveat

`(lamport, node, eid)` extends happens-before, and still ranks concurrent pairs.
That ranking is useful for logging; it is not causality.

### `capstone.py` — refuse the wall winner

Stamp both clocks, list VC-concurrent pairs, and record what wall order would
have elected — then refuse to treat it as authority. Sibling *merge* is
`dynamo-paper`, not this course.

---

## Where it stops

- No dotted version vectors / interval tree clocks
- No GPS / Spanner commit-wait (see the outline; not graded)
- No Dynamo truncation or cart merge (`dynamo-paper`)
- No Raft / linearizability (`consensus-from-scratch`)
- No sockets, threads, or `time.time()` in the grader

## Path

Part of the practitioner distributed path in [`DISTSYS.md`](../DISTSYS.md):
after `tcp-ip-from-scratch`, before `consistency-models-from-scratch`.
