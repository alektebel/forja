# Data Curation From Scratch

Build the pipeline that decides what a language model is trained on. A model
learns its data, duplicates included: a page copied a thousand times is
memorized, an eval question in the training set inflates the score, and a
synthetic trace with a wrong step teaches the wrong step. Every mechanism here
is a filter whose decisions a check can read back.

Standard library only, deterministic, and exact: similarities, ratios and
probabilities are `fractions.Fraction`, hashes are blake2b and sha256, and
nothing uses Python's salted `hash()`, a clock or `random`. It runs in the
browser and the Android app.

## The mechanisms

| File | Mechanism | The thing people get wrong |
|---|---|---|
| `normalize.py` | Normalization and exact dedup | Hashing raw bytes, so case and spacing defeat the filter |
| `shingles.py` | Shingles, Jaccard, a stable hash | Using `hash()`, which changes every process |
| `minhash.py` | MinHash signatures | Forgetting the empty set, so two empty pages never match |
| `lsh.py` | LSH bands and the S-curve | Bucketing bands without their index; removing unverified candidates |
| `clusters.py` | Union-find clusters, end-to-end dedup | Treating pairs as clusters, so a~b~c keeps two copies |
| `contamination.py` | 8-gram benchmark contamination | Padding short texts into one n-gram and flagging half the corpus |
| `quality.py` | Gopher-style quality rules | Exclusive bounds and unnamed rejections |
| `mixture.py` | Token mixture with epoch caps | Rounding shares so the total misses the budget |
| `verifier.py` | Synthetic trace verifier | Calling `eval()` on model output |

`corpus.py` is provided, not an exercise: six documents with an exact copy, a
near copy (Jaccard ~0.79), a document on the same topic that must survive
(Jaccard ~0.02), and a page that leaked the eval question. `minhash.params()` and
`verifier._tokens()` are provided too.

## The 29 stages

Each stage asks for one function. `python3 check.py` stops at the first stage
that is not done; `python3 check.py --all` shows every stage.

| # | File | Stage | You write |
|---|---|---|---|
| 1 | `normalize.py` | Normalize before you compare | `normalize` |
| 2 | `normalize.py` | A fingerprint for exact copies | `fingerprint` |
| 3 | `normalize.py` | Keep the first exact copy | `exact_dedup` |
| 4 | `shingles.py` | Word shingles | `shingles` |
| 5 | `shingles.py` | Exact Jaccard similarity | `jaccard` |
| 6 | `shingles.py` | A hash that survives a restart | `stable_hash` |
| 7 | `minhash.py` | One random permutation | `permute` |
| 8 | `minhash.py` | A MinHash signature | `signature` |
| 9 | `minhash.py` | Estimate Jaccard from two signatures | `estimate` |
| 10 | `lsh.py` | Cut a signature into bands | `bands` |
| 11 | `lsh.py` | Candidate pairs from matching bands | `candidates` |
| 12 | `lsh.py` | The S-curve | `collision_probability` |
| 13 | `lsh.py` | Choose bands for a threshold | `choose_bands` |
| 14 | `lsh.py` | Drop the false positives | `verify_pairs` |
| 15 | `clusters.py` | Union-find | `UnionFind.find, UnionFind.union` |
| 16 | `clusters.py` | From pairs to clusters | `clusters` |
| 17 | `clusters.py` | Near-duplicate removal, end to end | `dedup` |
| 18 | `contamination.py` | Word n-grams | `ngrams` |
| 19 | `contamination.py` | Flag training text that leaks the eval set | `contaminated` |
| 20 | `quality.py` | Word statistics | `word_stats` |
| 21 | `quality.py` | Repeated lines | `repeated_line_fraction` |
| 22 | `quality.py` | Name every rule a page breaks | `quality_reasons` |
| 23 | `mixture.py` | Token share per domain | `token_shares` |
| 24 | `mixture.py` | Allocate a token budget exactly | `allocate` |
| 25 | `mixture.py` | Cap how often a small domain repeats | `cap_epochs` |
| 26 | `verifier.py` | Evaluate arithmetic without eval() | `evaluate` |
| 27 | `verifier.py` | Check one reasoning step | `check_step` |
| 28 | `verifier.py` | Accept a trace only if every step holds | `verify_trace` |
| 29 | `verifier.py` | Filter a batch of synthetic traces | `run_batch` |

## Where it stops

Not here yet: a learned quality classifier calibrated on held-out labels,
temperature-based domain sampling, a scaling-law fit, and suffix-array exact
substring dedup. Real pipelines (datatrove, the RefinedWeb and FineWeb recipes)
run these same steps over billions of documents on many machines. The logic per
document is what you write here.

## Sources

- Broder, "On the resemblance and containment of documents" (1997): MinHash.
- Leskovec, Rajaraman, Ullman, *Mining of Massive Datasets*, ch. 3: LSH and the S-curve.
- Rae et al., "Scaling Language Models: Methods, Analysis & Insights from Training Gopher" (2021), appendix A: quality rules.
- Brown et al., "Language Models are Few-Shot Learners" (2020), appendix C: n-gram contamination.
- Lightman et al., "Let's Verify Step by Step" (2023): step-level verification of reasoning traces.
