# dylan-from-scratch design

## Thesis (one sentence)

After this course you can build a DYLAN-shaped index: a frequency-ordered label
trie with selectively shared graph indices, a disjoint cover for containment /
overlap / complex filters, key-ancestor bridges for cross-region search, and a
threshold rebuild rule for inserts — measured against exact filtered top-k on a
tiny fixed corpus.

## Mechanism table

| File | Mechanism | Thing people get wrong | Source (paper) |
|---|---|---|---|
| `world.py` | Provided: vectors, labels, flat foil graph, distance | — (not an exercise) | §2 toy Fig. 1 shape |
| `predicates.py` | Containment, overlap, AND/OR complex Φ | Treating containment as overlap (`∩ ≠ ∅` vs `⊇`) | Def 2.2 |
| `exact.py` | Exact label-filtered top-k (gold) | Ranking before filtering, or forgetting ties by id | Def 2.1–2.2 |
| `foils.py` | Pre-filter / post-filter / in-filter on a flat graph | Claiming in-filter “just works” under selective Φ | §1 challenges |
| `label_trie.py` | Frequency-ordered label trie, prefix, region, `I_l` | Inserting labels in arbitrary order (breaks shared prefixes) | Def 3.1, Alg 1 TrieInsert |
| `materialize.py` | Selective graph materialization by `log_size` | Materializing every trie node, or sharing when log_size drops | Def 3.3, Lem 3.4, Alg 1 buildGraph |
| `cover.py` | Disjoint cover: cont / over / complex | Returning nested nodes so regions overlap | Def 3.10, Alg 2 |
| `search.py` | Key ancestors + multi-graph filtered walk | Searching cover graphs in isolation (miss bridges) | Def 3.11, Alg 2–4 |
| `maintenance.py` | Threshold rebuild on size mismatch | Eager rebuild on every insert | §3.3, Thm 3.15 bound idea |
| `capstone.py` | Build index + DYLAN-Query end-to-end | Skipping key ancestors in the final query path | Alg 4 |

## Provided world

`world.py` is frozen: twelve objects with integer 2-d vectors and small label
sets, a planted sparse `FOIL_GRAPH` where a selective containment filter
disconnects qualified nodes, squared-L2 distance, and a tiny `GraphIndex`
(member set + adjacency + best-first filtered walk). No numpy, no FAISS, no
network. Graphs for DYLAN materialization are built as complete graphs on the
region (lesson is *which* sets get a graph and α-approx size, not HNSW layers —
those live in `vector-index-from-scratch`).

## Limit-case ladder

1. **Predicates** distinguish containment vs overlap on the same label set.
2. **Exact** gold ranks only admissible objects.
3. **Foils** — selective Φ: in-filter recall collapses on `FOIL_GRAPH`; pre-filter
   scans everyone with the label; post-filter over-retrieves.
4. **Trie** — frequency order yields shared prefixes; wrong order fragments the trie.
5. **Materialize** — root always gets a graph; share with parent while
   `log_size` stays equal; own graph when it drops → 2-approximate index.
6. **Cover** — overlap `{4,5}` yields disjoint trie nodes; nested duplicates stripped.
7. **Search** — cover-only walk misses a planted cross-region neighbor; key-ancestor
   graph restores it.
8. **Maintenance** — insert past threshold triggers one rebuild; eager would rebuild every time.
9. **Capstone** — full query matches exact gold on the fixture queries.

## Deliberately out of scope

- Full HNSW layer construction / `ef_construction` (cite `vector-index-from-scratch`)
- `supplementEdges` connectivity enhancement (Alg 1 lines 30–35)
- Paper-scale datasets (TripClick, YTB-Audio, …)
- Multi-threaded QPS / disk ANN
- Lazy delete compaction (tombstones only if mentioned in README)

## Session plan

| Session | Delivers | Exit gate |
|---|---|---|
| 0 | DESIGN.md | this file |
| 1 | world + all solutions + check.py | all PASS on solutions copy |
| 2 | hints, templates, mutations | templates TODO; mutations CAUGHT |
| 3 | README, solutions/README, root README + TODO | `python3 check.py` usable |

## Resources used

- https://arxiv.org/pdf/2611.12539 (arXiv:2611.12539)
- Stop-here: `vector-index-from-scratch` for HNSW walk / recall frontier
