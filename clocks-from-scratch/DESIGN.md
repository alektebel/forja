# clocks-from-scratch design

## Thesis (one sentence)

After this course you can stamp events with Lamport and vector clocks, prove
when wall time lies, and tell *happens-before* from a total order that is not
causal — on a provided integer-tick fabric, with no NTP and no `time.time()`.

## Mechanism table

| File | Mechanism | Thing people get wrong | Source |
|---|---|---|---|
| `world.py` | Provided: nodes, skewed wall offsets, send/recv log, fixed scenarios | — (not an exercise) | aphyr distsys-class § Nodes |
| `wall_order.py` | Sort events by per-node wall stamps | Trusting wall clocks across nodes when offsets jump | distsys-class § Wall Clocks |
| `lamport.py` | Lamport tick / send / receive (`max(local, msg)+1`) | On receive: `t = t_msg + 1` without taking `max` with local | Lamport 1978; distsys-class § Lamport Clocks |
| `vector_clock.py` | VC increment, merge (pointwise max), compare | Treating missing keys as “unknown” instead of 0; using scalar `<` on vectors | distsys-class § Vector Clocks |
| `happen_before.py` | Partial order from VCs (and from the message graph) | Equating Lamport total-order `<` with happens-before | Lamport; distsys-class causality diagrams |
| `total_order.py` | Lamport + process-id total order | Claiming that total order preserves causality for concurrent events | distsys-class § Lamport (total order caveat) |
| `capstone.py` | Stamp a scenario; list concurrent pairs; refuse wall siblings | Using wall order to pick a “winner” among concurrent writes | distsys-class § Vector Clocks (“past is shared”) |

## Provided world

`world.py` is frozen: `NodeId`, `Event` (local / send / recv), `Scenario` with a
deterministic wall-offset schedule (including a backward jump), and helpers that
replay sends so receive events carry the sender’s stamp payload. No sockets, no
threads, no `time` module in the grader path — one step is one integer tick.

## Limit-case ladder

1. **Wall order** looks fine on synchronized nodes → inject a backward jump /
   skew → a receive sorts *before* its matching send.
2. **Lamport** restores a total order consistent with message edges → still
   orders two concurrent locals arbitrarily.
3. **Vector clocks** leave concurrent events incomparable → coalesce /
   concurrent detection becomes honest.
4. **Happen-before** from VCs matches the transitive closure of the message
   graph on the provided scenarios.
5. **Total order** (Lamport+pid) is total and extends Lamport numbers, but
   disagrees with “causal past” on concurrent pairs.
6. **Capstone** stamps Dynamo-shaped concurrent writes and refuses to pick a
   wall-clock winner.

## Deliberately out of scope

- Dotted version vectors / interval tree clocks (outline mentions; not graded)
- GPS / TrueTime / Spanner commit-wait (prose only in README)
- Dynamo truncation, sibling merge, quorums (`dynamo-paper`)
- Raft / linearizability (`consensus-from-scratch`)
- Real NTP, `time.time()`, threads, sockets

## Session plan (agent chunks)

| Session | Delivers | Exit gate |
|---|---|---|
| 0 | DESIGN.md | this file |
| 1 | world + all solutions + check.py | all checks PASS on solutions copy |
| 2 | hints, templates, mutations | templates TODO; mutations CAUGHT |
| 3 | README, solutions/README, root README + TODO | `python3 check.py` usable |

## Resources used

- [`tutorials-reference/distsys-class/`](../tutorials-reference/distsys-class/) § Clocks
- Lamport, “Time, Clocks, and the Ordering of Events in a Distributed System” (1978)
- Stop-here: `dynamo-paper/vector_clock.py` for sibling reconciliation after this course
