# Vector Index From Scratch

Build the exact answer, then two approximations of it (IVF and HNSW), a compressed one
(int8) and metadata filters, and measure what each one gives up: recall, work, time on the
clock, bytes per vector and build time. Pure Python, standard library only. NumPy, if you
have it, adds one line to the benchmark.

An approximate index is a trade, and a trade means something only when both sides are
measured. "12x faster than brute force" survives review while the recall it cost does not
appear anywhere. This course builds the exact index first, keeps it as the gold for every
later stage, and makes each approximation pay for its speed in a number.

Each stage asks for **one function**. `python3 bench.py` runs as much as you have written.

## How to work

```bash
python3 check.py          # grade up to the first stage that is not done
python3 check.py 12       # grade one stage
python3 bench.py --quick  # see what your index can do now (bench.py: 2,000 vectors)
```

The page for each stage is in `stages/`. Given, not exercises: `world.py` (the vectors,
queries, metadata, a counting score function and a pretend clock) and `bench.py`.

## The path

| Stages | File | When you finish |
|---|---|---|
| 1-6 | `exact.py` | The exact top k, and recall@k against a gold |
| 7-9 | `measure.py` | Work per query, time of one call, median latency |
| 10-15 | `kmeans.py` | k-means with a k-means++ start, seeded |
| 16-19 | `ivf.py` | **IVF**: open only the nearest lists; its bytes |
| 20-22 | `tune.py` | The recall/work frontier, a setting chosen on one query set and reported on another |
| 23-33 | `hnsw.py` | **HNSW**: levels, undirected links, pruning, the greedy walk, the ef pool, insert, build, search; its bytes |
| 34-35 | `hnsw.py` | Deletion by tombstone, and a search that walks past them |
| 36-39 | `quant.py` | **int8**: a range per dimension, clamped codes, an exact query |
| 40-43 | `filters.py` | **Metadata filters**: pre-filter, post-filter, and over-fetching |
| 44 | `compare.py` | Choose an index at equal recall |

| # | Function | Stage |
|---|---|---|
| 1 | `exact.dot` | Score two vectors |
| 2 | `exact.normalize` | Unit vectors, once |
| 3 | `exact.scan` | The exact top k |
| 4 | `exact.recall_at_k` | Recall at k |
| 5 | `exact.mean_recall` | Recall over many queries |
| 6 | `exact.exact_gold` | The gold is the exact answer |
| 7 | `measure.work_per_query` | Count the work |
| 8 | `measure.timed` | Time one call |
| 9 | `measure.median_latency` | The median latency |
| 10 | `kmeans.squared_l2` | Squared distance |
| 11 | `kmeans.nearest` | The nearest centroid |
| 12 | `kmeans.update` | Move the centroids |
| 13 | `kmeans.weighted_pick` | A weighted draw |
| 14 | `kmeans.plus_plus` | k-means++ |
| 15 | `kmeans.kmeans` | Lloyd's iterations |
| 16 | `ivf.build_ivf` | Build the inverted lists |
| 17 | `ivf.probe` | Which lists to open |
| 18 | `ivf.ivf_search` | Search the opened lists |
| 19 | `ivf.ivf_bytes` | What IVF costs in memory |
| 20 | `tune.frontier` | The frontier |
| 21 | `tune.smallest_setting` | The smallest that is good enough |
| 22 | `tune.tune_and_report` | Tune on one set, report on another |
| 23 | `hnsw.draw_level` | Draw a level |
| 24 | `hnsw.connect` | Links go both ways |
| 25 | `hnsw.prune` | Keep the closest neighbours |
| 26 | `hnsw.greedy` | The greedy walk |
| 27 | `hnsw.visit` | Visit new neighbours |
| 28 | `hnsw.search_layer` | A pool of ef |
| 29 | `hnsw.link_layer` | Link a new node in one layer |
| 30 | `hnsw.insert` | Insert a node |
| 31 | `hnsw.build_hnsw` | Build the graph |
| 32 | `hnsw.hnsw_search` | Search the graph |
| 33 | `hnsw.hnsw_bytes` | What HNSW costs in memory |
| 34 | `hnsw.delete` | Delete with a tombstone |
| 35 | `hnsw.search_alive` | Search past the tombstones |
| 36 | `quant.fit_int8` | Fit a range per dimension |
| 37 | `quant.quantize` | Numbers to codes |
| 38 | `quant.dequantize` | Codes back to numbers |
| 39 | `quant.int8_search` | Search with an exact query |
| 40 | `filters.matches` | Match the metadata |
| 41 | `filters.pre_filter_search` | Filter, then search |
| 42 | `filters.post_filter_search` | Search, then filter |
| 43 | `filters.overfetch_search` | Ask again for more |
| 44 | `compare.choose` | Choose at equal recall |

## What you get at the end

`python3 bench.py` with the solutions in place (2,000 unit vectors of 32 numbers in 60 loose
clusters, k = 10, each dial tuned to recall 0.95 on 40 queries and measured on 40 others;
one run of Python 3.13 on a shared 4-core Linux box, so the milliseconds are indicative):

| index | recall@10 | work / query | ms / query | bytes / vector | build s |
|---|---|---|---|---|---|
| exact, Python scan | 1.000 | 2000 | 2.78 | 128 | — |
| exact, NumPy (one BLAS matmul) | 1.000 | 2000 | 0.10 | 128 | — |
| IVF, 32 lists, nprobe = 12 | 0.975 | 801 | 1.28 | 134 | 8.11 |
| HNSW, M = 8, ef = 48 | 0.972 | 368 | 0.66 | 190 | 1.75 |
| int8 scan, exact query | 0.993 | 2000 | 7.33 | 32 | 0.01 |

The frontier on the held-out queries (recall / work per query):

| nprobe | 1 | 2 | 4 | 8 | 16 |
|---|---|---|---|---|---|
| IVF | 0.59 / 71 | 0.73 / 138 | 0.84 / 270 | 0.93 / 537 | 0.99 / 1056 |

| ef | 10 | 20 | 40 | 80 | 160 |
|---|---|---|---|---|---|
| HNSW | 0.78 / 149 | 0.92 / 211 | 0.96 / 323 | 1.00 / 546 | 1.00 / 891 |

Deleting 20% of the vectors with tombstones keeps recall at 1.000 against the exact answer of
the live vectors, and costs 1574 scores a query instead of 368: the pool grew by 400.

A rare filter, `{"source": "patent"}` (5% of the vectors), k = 10:

| method | rows back (of 10) | recall@10 | work / query |
|---|---|---|---|
| pre-filter, then exact scan | 10.0 | 1.000 | 101 |
| post-filter the HNSW top 10 | 0.5 | 0.050 | 368 |
| post-filter, over-fetch k, 2k, 4k ... | 10.0 | 0.985 | 3626 |

### Read the two clocks together

HNSW scores 368 vectors a query where brute force scores 2,000: 5.4x less work. On the
clock it is 4x faster than the Python scan, and **6.6x slower than the NumPy scan**. The
NumPy line does all 2,000 dot products in one call into BLAS, compiled and vectorised; every
node HNSW visits costs Python loop turns, a heap push and a dict lookup, each hundreds of
times slower than a multiply-add inside BLAS. At 2,000 vectors that overhead wins. It is why
the checks assert the **work counter**, which measures the algorithm, and why `bench.py` prints
the clock next to it instead of hiding it: both are true. The work gap grows with n (brute
force is linear, the HNSW walk is close to logarithmic), so at a few million vectors the
graph wins on the clock too, in C (hnswlib, FAISS) as well as here. int8 is the opposite
case: 4x fewer bytes, and slower in Python, because restoring each code is more Python
work; in C the smaller rows are faster to read.

## Design decisions

- **Exact before approximate.** Stage 3 is the gold for every later stage: recall is
  measured against the exact top k of the same query (stage 6), never against the
  approximate answer itself.
- **Recall is divided by the relevant keys, not by k** (stage 4).
- **Unit vectors once.** Vectors are normalized when stored (stage 2), so a dot product is a
  cosine and a search costs one dot product per vector, not two norms.
- **Ties keep insertion order** (stage 3), and every random draw is seeded (k-means++ in
  stage 14, levels in stage 31). Otherwise the frontier moves between runs and a better
  setting cannot be told from a luckier draw.
- **k-means++ seeding** (stages 13-14): each next centroid drawn by squared distance to the
  nearest one chosen. An empty cluster keeps its centroid, never a NaN (stage 12).
- **IVF probes the nearest centroids**, not the first lists, and ranks the opened lists
  together, once (stages 17-18).
- **Tune on one query set, report on another** (stage 22). Both recalls are returned, so the
  gap is in the output. In `bench.py --quick`, HNSW reached 0.957 on the tune queries and
  0.945 on the held-out ones.
- **HNSW links are undirected** (stage 24), and pruning removes a link from both ends
  (stage 25). M links a node above layer 0, 2M in layer 0.
- **ef is the pool width, not the result count** (stages 28, 32): the walk keeps the ef best
  nodes it has seen, returns the k best of them, and refuses ef < k.
- **Deletion is a tombstone, not an unlink** (stage 34). The node stays as a stepping stone;
  the search widens k and ef by the number of tombstones (stage 35), so the cost is visible.
  Real systems rebuild when tombstones pile up.
- **int8 clamps, and the distance is asymmetric** (stages 37, 39): a value outside the fitted
  range is clamped, not wrapped, and the query stays exact.
- **Pre-filter vs post-filter** (stages 41-43): post-filtering an approximate top k returns
  too few rows when the filter is rare (0.5 of 10 above); over-fetching repairs it at many
  times the work; pre-filtering is exact and costs one score per match.
- **Compare at equal recall** (stage 44): only rows that reach the floor are compared, on the
  cost you choose (work, bytes or milliseconds).
- **Bytes as C would store them**: float32 vectors, int32 ids and links. Python objects are
  far bigger and say nothing about the index.

## Verification

```bash
python3 validate_course.py                                           # pages, examples, checks, bench
python3 ../.claude/skills/stage-critic/scripts/critic.py .           # planted bugs, prefix, templates
```

The critic plants 144 wrong versions of the 44 functions (`_build/variants.py`: recall divided
by k, ties by key, the first lists instead of the nearest, one-way links, a pool never trimmed,
unlink on delete, a wrap instead of a clamp, a quantized query, post-filtering with no repair,
and more) and every one is caught at its own stage; 18 correct alternatives are accepted.

## Where this stops

- **No neural embeddings.** The vectors are synthetic clusters from `world.py`: no model can
  be downloaded here reliably. A real embedding model changes the numbers, not the index.
  `rag-from-scratch` turns text into (TF-IDF) vectors.
- **No diversity heuristic in HNSW.** Real HNSW skips a neighbour that is reachable through
  another (the paper's heuristic); this graph keeps the M nearest, pruned symmetrically. On
  tight, well-separated clusters that plain graph can split into islands.
- **Scalar quantization only.** Product quantization (a codebook per sub-vector) is the next
  step; the clamp and the asymmetric distance are where the lesson is.
- **Filters are pre or post.** Filtering inside the walk, and label-aware graphs, are
  `dylan-from-scratch`.
- **One thread, in memory, no persistence, small n.** At 2,000 vectors the numbers are honest
  about the mechanism and silent about caches and disks.
