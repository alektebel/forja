# DYLAN From Scratch

Label-filtered approximate nearest neighbor search without letting a selective
filter turn your HNSW into an island archipelago.

Paper: [Dynamic Graph Indexing for Label-Filtered ANNS](https://arxiv.org/pdf/2611.12539)
(arXiv:2611.12539 — Jiang, Yang, Zhang, Yang, Wang; SIGMOD / PACMMOD 2026).
Stop-here for HNSW layers and the recall frontier:
[`vector-index-from-scratch`](../vector-index-from-scratch/).

## Scope, honestly

Production systems also fight disk ANN, multi-threaded QPS, and
`supplementEdges` connectivity patches. This directory isolates the **DYLAN
ladder**: predicates → exact gold → why pre/post/in-filter fail → frequency
trie → selective `log_size` materialization → disjoint cover → key-ancestor
bridges → threshold rebuilds → end-to-end query.

One mechanism deeply beats nine gestured at. Graphs here are tiny complete
(or planted sparse) adjacency structures; the graded lesson is *which sets get
a graph* and *how filters select regions*, not HNSW layer construction.

| File | The mechanism | The thing people get wrong |
|---|---|---|
| `world.py` | Provided: vectors, labels, FOIL_GRAPH | — (not an exercise) |
| `predicates.py` | cont / over / ∧∨ Φ | Implementing containment as overlap |
| `exact.py` | Exact filtered top-k + work | Ranking everyone, then filtering (fake gold) |
| `foils.py` | Pre / post / in-filter on a flat graph | Believing in-filter survives selective Φ |
| `label_trie.py` | Frequency-ordered trie, prefix, region | Inserting labels in raw id order |
| `materialize.py` | Share vs rematerialize by `log_size` | One graph per trie node |
| `cover.py` | Disjoint cover of O_Φ | Leaving nested parent+child in N |
| `search.py` | Key ancestors + multi-graph walk | Searching cover graphs with no bridges |
| `maintenance.py` | Rebuild iff \|G\|/\|O_u\| > τ | Eager rebuild on every insert |
| `capstone.py` | Build + DYLAN-Query vs gold | Skipping materialize |

**11 graded checks.** Mutation table: 10 planted bugs, all must be CAUGHT.

---

## How to use this directory

```bash
cd dylan-from-scratch
python3 check.py            # what to build next
python3 check.py --all      # every step
```

Templates are at the top level. Complete versions are in `solutions/`.
`world.py` is provided — do not rewrite it.

---

## The ladder

### `predicates.py` — what the filter means

`cont(f_q)` is subset; `over(f_q)` is nonempty intersection. Confusing them
silently returns the wrong O_Φ for every later stage.

### `exact.py` — the gold you measure against

Filter, then rank by squared L2 (tie-break id). Work equals |O_Φ|. If work is
n, you built post-filter and called it exact.

### `foils.py` — three ways to be wrong

On `FOIL_GRAPH`, cont({1,2}) nodes are bridged only through `o11` (label {4}).
In-filter from `o1` cannot reach `{o5,o6}`. Pre-filter is correct but scans
O_Φ; post-filter scores everyone.

### `label_trie.py` — shared prefixes

Order each object's labels by `(-frequency, id)`, append `#`, insert. Region(u)
is the subtree. Wrong order fragments objects that should share a path.

### `materialize.py` — selective graphs

`log_size = ⌊log₂ |O_u|⌋`. Materialize on root or when log_size drops vs parent;
otherwise share and mark the heavy child. Every region gets a 2-approximate
index (Lem 3.4). HNSW *layers* stay in `vector-index-from-scratch`.

### `cover.py` — which trie nodes answer Φ

Alg 2: contSearch / overSearch / complex AND-OR, then strip nested nodes so
regions partition O_Φ.

### `search.py` — bridges

A key ancestor has cover hits under ≥2 children; its graph can connect
otherwise isolated regions. The planted bridge fixture makes the trap loud.

### `maintenance.py` — updates without constant rebuilds

Rebuild when `|O_G| / |O_u| > τ` (default 4). Eager rebuilds every insert; the
ledger shows the gap.

### `capstone.py` — put it together

`build_trie` → `materialize` → `dylan_query` on the fixture queries; recall 1.0
vs exact gold.

---

## Where it stops

- No TripClick / YTB-Audio scale benchmarks
- No `supplementEdges`, no multi-thread QPS claims
- No disk / Filtered-DiskANN
- HNSW construction details: `vector-index-from-scratch`
- Wire protocol / SQL filters: roadmap `vector-store-from-scratch`

## Mutations

| Bug | File | Check |
|---|---|---|
| Containment as overlap | `predicates.py` | 1 |
| Exact = score all then filter | `exact.py` | 3 |
| In-filter admits everyone | `foils.py` | 4 |
| Trie sorted by id only | `label_trie.py` | 5 |
| Graph on every trie node | `materialize.py` | 6 |
| Never strip nested covers | `cover.py` | 7 |
| No key ancestors / no bridge | `search.py` | 8 |
| Rebuild uses `>=` tau | `maintenance.py` | 10 |
| Capstone skips materialize | `capstone.py` | 11 |
