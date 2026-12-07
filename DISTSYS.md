# Distributed systems path — aphyr/distsys-class → forja

Syllabus source: Kyle Kingsbury’s
[`tutorials-reference/distsys-class/`](tutorials-reference/distsys-class/)
([upstream](https://github.com/aphyr/distsys-class)), with optional Maelstrom labs
as *shapes* for provided worlds — never as a runtime dependency.

`DISTRIBUTED.md` in this repo is the **NCCL / training-comms** map (I9 / H1).
This file is the **practitioner distributed-systems** map (consistency, clocks,
gossip, CRDTs, consensus, ops patterns).

## Path through what already ships

Follow aphyr’s outline; do the graded forja module when one exists.

| aphyr section (outline) | Forja module | Status |
|---|---|---|
| Nodes and networks / low-level protocols (TCP) | `tcp-ip-from-scratch` | ready |
| Concurrent / async servers (patterns half) | `concurrent-servers-from-scratch` | ready |
| Queues / workers | `queue-and-workers-from-scratch` | ready |
| Logical / vector clocks, happens-before (not Dynamo merge) | `clocks-from-scratch` | ready |
| Vector clocks, sloppy quorum, gossip membership, Merkle anti-entropy | `dynamo-paper` | ready |
| Raft / consensus / linearizability | `consensus-from-scratch` (H6) | ready |
| Failover / recovery drills | `failover-from-scratch` (H8) | ready |
| Pub/sub broker as a protocol | `mqtt-broker-from-scratch` | ready |
| System-design catalog (cache, hashing, …) | `system-design` (prose) / A5 cache path | mixed |

Suggested order for a “course week”: **tcp-ip → concurrent-servers → dynamo-paper →
consensus → failover**, with the outline open beside each README for vocabulary
(safety/liveness, sticky vs majority available, linearizability vs sequential).

## Gaps worth a graded module (from the outline + Maelstrom labs)

One mechanism deeply; stdlib + integer ticks; Maelstrom is the *lab brief*, not
the harness.

| Idea | aphyr / Maelstrom anchor | Candidate slug | Status |
|---|---|---|---|
| **Logical time** — Lamport clocks, vector clocks as the lesson (not buried inside Dynamo) | Clocks §; causality diagrams | `clocks-from-scratch` | **ready** (10 checks) |
| **Consistency ladder** — monotonic / RYW / causal / sequential / linearizable as checkable histories | Consistency § | `consistency-models-from-scratch` | **new** |
| **Gossip broadcast** — epidemic fanout, anti-entropy, partition healing measured | Broadcast lab | `gossip-broadcast-from-scratch` | **new** |
| **CRDTs** — G-Set, PN-Counter, then one observed-remove set; convergence under reorder | CRDT labs | `crdt-from-scratch` | **new** |
| **Idempotent / CALM services** — when you can avoid consensus | Avoid Consensus / CALM | fold into patterns README or thin module | **new** |
| **Transactor / single-writer log** — Datomic-shaped persistent tree + shared state | Datomic labs | `transactor-from-scratch` | **new** |

Do **not** re-author Raft (`consensus-from-scratch`) or Dynamo’s full stack
(`dynamo-paper`) from this outline — cite them and move on.

## How to build the next gap

Use [`.claude/skills/forja-course/`](.claude/skills/forja-course/). Cite a
**specific outline heading** (e.g. “Vector Clocks”, “Causal consistency”) in
`DESIGN.md`, not the whole repo. Prefer Maelstrom’s *workload* (ops + checker
claims) as the provided world’s scenario list.

## Local paths

| What | Where |
|---|---|
| Outline + six-day schedule | `tutorials-reference/distsys-class/` |
| Fetch provenance | `tutorials-reference/distsys-class/UPSTREAM.md` |
| NCCL / training (different track) | `DISTRIBUTED.md` |
