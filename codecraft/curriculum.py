"""Built-in course metadata: what each graded check teaches, and how to unstick.

This is the default curriculum shipped with the existing projects in the repo.
An authored course overrides it entirely with its own `course.py` (see
`scaffold.py`), so this file is only a fallback for directories that carry a
plain `check.py`.

Keyed by (project directory, check index). Titles/files are read from the
checker output at runtime, so this file never has to stay in sync with them —
a missing entry simply degrades gracefully to the checker's own detail.
"""

# Concept tags are shared across projects on purpose: the same tag failing in
# three different directories is a pattern in how you think, not bad luck.
# Keep this list small and reused.
TAGS = {
    "merging", "determinism", "ordering", "boundary", "numerical-stability",
    "masking", "exactness", "cost-model", "data-structure", "aliasing",
    "invariants", "hashing", "eviction", "tree-structure", "allocation",
    "cow", "similarity", "routing", "plumbing", "attribution", "regression",
    "optimization", "partitioning", "consistency", "availability",
    "reconciliation", "membership", "lifecycle", "stateless-vs-stateful",
    "authorization", "messaging", "storage", "networking", "capacity",
    "observability", "queueing", "slo", "diagnosis", "rollout", "encoding",
    "assembly", "symbol-resolution", "execution", "parsing", "codegen",
    "register-allocation", "simt-divergence", "synchronization",
    "sparsity", "compression", "recurrence", "denoising", "inner-loop",
    "sharding", "collectives", "schedule", "precision", "tiling",
    "recompute", "partition", "online-softmax", "memory-horizon",
}

# project -> {check index -> {"tags": [...], "action": str, "predict": str}}
CURRICULUM = {

    "context-caching": {
        1: {"tags": ["plumbing"],
            "action": "Implement the plain-list vector helpers (dot, softmax, "
                      "matmul) first — everything above is built from them.",
            "predict": "the shape of a 2x3 times 3x2 result."},
        2: {"tags": ["data-structure"],
            "action": "append/truncate/clone must keep keys and values aligned; "
                      "clone must deep-copy rows, not share them.",
            "predict": "mutating a clone leaves the original untouched."},
        3: {"tags": ["exactness"],
            "action": "Cached attention must equal uncached attention within "
                      "tolerance — append the new K/V and attend over all rows.",
            "predict": "the max difference between cached and uncached."},
        4: {"tags": ["cost-model"],
            "action": "Prefill is quadratic in prompt length; decode is linear. "
                      "Count multiply-adds to make the difference concrete.",
            "predict": "the ratio of prefill work at 128 vs 64 tokens."},
        5: {"tags": ["numerical-stability"],
            "action": "layer_norm needs a variance epsilon; gelu uses the tanh "
                      "approximation. Match the checker's tolerance exactly.",
            "predict": "layer_norm of a constant vector."},
        6: {"tags": ["exactness"],
            "action": "Generation with the cache must be token-identical to the "
                      "no-cache path — same logits, same argmax.",
            "predict": "the generated token sequence with and without cache."},
        7: {"tags": ["aliasing"],
            "action": "truncate must cut keys and values together; clone must not "
                      "share rows; prefix reuse must not mutate the source request.",
            "predict": "reusing a prefix twice gives the same continuation."},
        8: {"tags": ["hashing"],
            "action": "Hash each token block, then CHAIN: the child's hash includes "
                      "the parent's, so identical prefixes share one key.",
            "predict": "do two prompts sharing a prefix produce one shared block?"},
        9: {"tags": ["eviction", "aliasing"],
            "action": "Match the longest cached prefix, evict by policy, and keep "
                      "per-request isolation — one request must not evict another's "
                      "pinned blocks.",
            "predict": "the hit length for a prompt sharing 2 of 3 blocks."},
        10: {"tags": ["tree-structure"],
             "action": "Radix matching walks edge labels and SPLITS a node when a "
                       "prefix ends mid-edge — test the split explicitly.",
             "predict": "the tree shape after inserting 'abc' then 'abd'."},
        11: {"tags": ["eviction"],
             "action": "Evict leaves first; pinned nodes are exempt. Walk to find "
                       "a valid victim rather than evicting the root.",
             "predict": "which node is evicted when all are leaves."},
        12: {"tags": ["allocation"],
             "action": "The block allocator hands out fixed-size blocks and grows "
                       "the block table; track free/used and refcounts.",
             "predict": "how many blocks a 17-token sequence with block=8 needs."},
        13: {"tags": ["cow", "aliasing"],
             "action": "fork shares blocks by reference (refcount++); a WRITE to a "
                       "shared block copies it first (refcount--, new block).",
             "predict": "does writing to a fork change the parent's tokens?"},
        14: {"tags": ["similarity", "boundary"],
             "action": "Exact cache first, then a semantic threshold — tune it so "
                       "near-duplicates hit but distinct prompts miss.",
             "predict": "whether a reworded question should be a hit."},
        15: {"tags": ["routing"],
             "action": "Route each request to the replica that already holds its "
                       "prefix; fall back to least-loaded when nobody does.",
             "predict": "the hit rate after routing vs round-robin."},
        16: {"tags": ["plumbing", "exactness"],
             "action": "Capstone: wire prefix + paged + semantic caches together and "
                       "keep the output identical to the uncached model.",
             "predict": "compute saved (%) and whether output is bit-identical."},
    },

    "contextcite": {
        1: {"tags": ["partitioning"],
            "action": "Split text into sources with offsets precise enough to "
                      "rebuild the full context byte-for-byte.",
            "predict": "the number of sources in a 3-sentence passage."},
        2: {"tags": ["plumbing"],
            "action": "Rebuild the ablated context from a kept-source mask, "
                      "preserving order and spacing exactly.",
            "predict": "the context when only source 2 is kept."},
        3: {"tags": ["numerical-stability"],
            "action": "logit-prob = logit[target] - logsumexp(logits); subtract the "
                      "max inside logsumexp so it never overflows.",
            "predict": "log-prob of a token with logit 0 among [0,0,0]."},
        4: {"tags": ["aggregation"],
            "action": "Aggregate per-token logit-probs into one response score — "
                      "pick sum or mean and apply it consistently.",
            "predict": "sum vs mean on a 4-token response."},
        5: {"tags": ["attribution"],
            "action": "Sample a binary design matrix over sources; each row is a "
                      "kept/dropped subset of the context.",
            "predict": "how many distinct rows a 5-source sampler can produce."},
        6: {"tags": ["optimization"],
            "action": "Coordinate-descent LASSO: soft-threshold each coordinate and "
                      "standardise inputs so the penalty is comparable across sources.",
            "predict": "soft_threshold(0.5, 1.0)."},
        7: {"tags": ["optimization"],
            "action": "Fit should recover a known sparse signal — check the support "
                      "and the coefficient signs against ground truth.",
            "predict": "which coefficients are exactly zero."},
        8: {"tags": ["attribution", "optimization"],
            "action": "End-to-end: abduction (drop sources) -> design matrix -> LASSO "
                      "-> per-source attribution scores.",
            "predict": "the coefficient on the source the answer actually needs."},
        9: {"tags": ["cost-model"],
            "action": "Span attribution reuses the same ablation samples — assert the "
                      "number of model calls does NOT grow with span count.",
            "predict": "model calls with 1 source vs 4 spans."},
        10: {"tags": ["regression"],
             "action": "Spearman: rank both vectors and correlate the ranks; assign "
                       "average ranks on ties.",
             "predict": "Spearman of a perfectly reversed ranking."},
        11: {"tags": ["regression"],
             "action": "Held-out LDS and top-k drop: measure whether the surrogate "
                       "predicts on ablations it never saw.",
             "predict": "LDS of a perfect ranker."},
        12: {"tags": ["attribution"],
             "action": "Applications: verify a claim by ablation, and prune sources "
                       "the surrogate calls dead.",
             "predict": "whether removing the top source flips the answer."},
        13: {"tags": ["attribution"],
             "action": "Detect a poisoned source: its coefficient should dominate, "
                       "and no honest source should be a perfect predictor.",
             "predict": "the coefficient profile with one injected source."},
        14: {"tags": ["regression", "attribution"],
             "action": "Leave-one-out fails under redundancy — two identical sources "
                       "split the credit and each looks unimportant. Reproduce it.",
            "predict": "each duplicate's leave-one-out score."},
    },

    "dynamo-paper": {
        1: {"tags": ["partitioning"],
            "action": "Ring: place a node's tokens, find a key's successor clockwise, "
                      "and remove the node's tokens when it leaves.",
            "predict": "who coordinates a key between two nodes."},
        2: {"tags": ["partitioning", "consistency"],
            "action": "preference_list walks virtual tokens clockwise and must SKIP "
                      "nodes already chosen, returning N DISTINCT nodes.",
            "predict": "N when the ring has fewer than N nodes."},
        3: {"tags": ["partitioning"],
            "action": "Adding/removing a node should move about 1/N of the keys; "
                      "measure balance as max/min load across nodes.",
            "predict": "the fraction of keys that move when one node joins."},
        4: {"tags": ["partitioning"],
            "action": "Strategy 3: fixed partitions (a fixed Q), each node owns "
                      "several — routing is a table lookup, not a ring walk.",
            "predict": "how key movement compares to the ring."},
        5: {"tags": ["ordering"],
            "action": "Vector clocks compare pointwise: equal, descendant, ancestor, "
                      "or concurrent — get all four cases right.",
            "predict": "the relation between {A:1} and {A:1,B:1}."},
        6: {"tags": ["reconciliation"],
            "action": "On conflicting siblings, reconcile with the paper's rule and "
                      "MERGE the clocks so the result dominates both.",
            "predict": "the merged clock of two concurrent writes."},
        7: {"tags": ["ordering"],
            "action": "Truncate the clock by dropping the oldest entries when it "
                      "exceeds the cap, keeping recent causality.",
            "predict": "which entries survive a cap of 2."},
        8: {"tags": ["data-structure"],
            "action": "A storage node keeps the value plus all its siblings; a read "
                      "returns every sibling, not just the newest.",
            "predict": "the sibling count after two concurrent writes."},
        9: {"tags": ["quorum", "consistency"] if False else ["consistency"],
            "action": "N/R/W put and get: write to N preference nodes, read from R, "
                      "and R+W>N is what guarantees overlap.",
            "predict": "whether R=1,W=1,N=3 can read a stale value."},
        10: {"tags": ["consistency"],
             "action": "Reads collect siblings from R nodes; read repair pushes the "
                       "newest value back to the stale replicas it saw.",
             "predict": "which replicas get repaired on a read."},
        11: {"tags": ["availability", "consistency"],
             "action": "Sloppy quorum: when a preference node is down, write to the "
                       "next live node and store a HINT saying where it belongs.",
             "predict": "hint count after one node is down."},
        12: {"tags": ["availability"],
             "action": "Deliver hints when the owner returns, then delete the local "
                       "copy — delivery must be idempotent.",
             "predict": "what happens if the same hint is delivered twice."},
        13: {"tags": ["tree-structure"],
             "action": "Merkle tree: hash leaves (key ranges), hash pairs upward; the "
                       "diff walks only branches whose hashes differ.",
             "predict": "how many nodes one changed key dirties."},
        14: {"tags": ["consistency"],
             "action": "Anti-entropy is a UNION of values, reconciled with the same "
                       "clock logic — not blind last-write-wins.",
             "predict": "the value after syncing two divergent replicas."},
        15: {"tags": ["membership"],
             "action": "Gossip converges in O(log S): each round every node tells a "
                       "few peers; track rounds to full knowledge.",
             "predict": "rounds for 64 nodes to all learn one fact."},
        16: {"tags": ["membership"],
             "action": "Failure detection is local (heartbeat + suspicion), and seeds "
                       "are how a brand-new node joins without a full member list.",
             "predict": "how a node is declared dead with no central registry."},
        17: {"tags": ["plumbing"],
             "action": "Capstone: run the cart workload against the full cluster and "
                       "hit the stated availability target.",
             "predict": "successful-write rate under 30% node churn."},
    },

    "video-world-model-from-scratch": {
        "title": "Video World Model From Scratch",
        "blurb": "VAE latents, flow matching, 3D RoPE, a DiT block with adaLN-Zero, "
                 "block-causal masks, diffusion forcing, action conditioning, VQ "
                 "tokens and latent actions on a tiny playable game.",
        "level": "advanced",
        "order": 32,
    },
    "deploy-and-debug": {
        1: {"tags": ["capacity"],
            "action": "KV cache bytes/token = 2 * layers * KV_HEADS * head_dim * "
                      "bytes. Using query heads sizes the fleet 4x too large.",
            "predict": "bytes/token for Llama-3-8B (8 KV heads)."},
        2: {"tags": ["capacity", "availability"],
            "action": "Size the fleet from concurrency and tokens/s, then subtract "
                      "the failure tolerance R+W>N implies.",
            "predict": "how many nodes can die and quorum still hold."},
        3: {"tags": ["observability"],
            "action": "Percentiles are not averages: sort and take the rank. p99 is "
                      "where the outliers live.",
            "predict": "p50 and p99 of [1,2,3,4,100]."},
        4: {"tags": ["queueing"],
            "action": "Little's law and fan-out: one slow dependency multiplies the "
                      "tail across parallel calls.",
            "predict": "tail latency with 10 parallel 100ms calls."},
        5: {"tags": ["slo"],
            "action": "SLO is an objective over a window; error budget = 1 - SLO; "
                      "burn rate is how fast you are spending it.",
            "predict": "the error budget for 99.9% over 30 days."},
        6: {"tags": ["diagnosis"],
            "action": "Map each fault to its metric signature: KV full -> cache-miss "
                      "spike; overload -> queue growth.",
            "predict": "the signature of a full KV cache."},
        7: {"tags": ["diagnosis"],
            "action": "Undersized KV and overload look similar — separate them by "
                      "cache-hit rate and memory, not latency alone.",
            "predict": "which metric distinguishes the two."},
        8: {"tags": ["diagnosis"],
            "action": "Store faults: node down, hint backlog, and gossip disagreement "
                      "each have a distinct fingerprint.",
            "predict": "the fingerprint of hinted-handoff backlog."},
        9: {"tags": ["diagnosis"],
            "action": "Node down with QUORUM MET (hint backlog) differs from "
                      "STRICT-quorum failure (write errors).",
            "predict": "which one still serves reads."},
        10: {"tags": ["lifecycle"],
             "action": "Liveness RESTARTS a hung process; readiness REMOVES it from "
                       "the load balancer. Do not confuse the two.",
             "predict": "what a failing readiness probe does."},
        11: {"tags": ["rollout"],
             "action": "Canary: compare canary against control on the same traffic, "
                       "with enough samples to see the effect.",
             "predict": "whether 90 samples can detect a 2% regression."},
        12: {"tags": ["rollout"],
             "action": "Auto-rollback on burn-rate, not a single blip — a 30-second "
                       "spike must not page.",
             "predict": "whether a 30s spike trips a 1h-budget alarm."},
    },

    "dylan-from-scratch": {
        1: {"tags": ["data-structure"],
            "action": "Containment is subset (f_q ⊆ f_o); overlap is nonempty "
                      "intersection — never implement one as the other.",
            "predict": "cont({1,2,5}) on labels {1,2,4}."},
        2: {"tags": ["data-structure"],
            "action": "Compose AND/OR over atoms; filter_ids returns the sorted "
                      "fixture objects that satisfy Φ.",
            "predict": "cont{1,2} on the fixture corpus."},
        3: {"tags": ["exactness", "cost-model"],
            "action": "Exact filtered top-k: filter first, then rank; work equals "
                      "|O_Φ|, not n.",
            "predict": "work for cont{1,2} (five distance evals)."},
        4: {"tags": ["routing", "invariants"],
            "action": "On FOIL_GRAPH, in-filter from o1 cannot cross o11 under "
                      "cont{1,2}; pre-filter is correct; post-filter scores all n.",
            "predict": "in-filter recall from o1 (< 1.0)."},
        5: {"tags": ["tree-structure", "ordering"],
            "action": "Frequency-ordered trie: sort labels by (-freq, id), append #; "
                      "region(u) is the subtree.",
            "predict": "ordered_labels for o4 → [1,4,3,#]."},
        6: {"tags": ["tree-structure", "cost-model"],
            "action": "Materialize when root or log_size drops vs parent; else share. "
                      "Every region gets a 2-approximate index.",
            "predict": "whether every node gets its own graph (it must not)."},
        7: {"tags": ["tree-structure", "partitioning"],
            "action": "Disjoint cover via cont/over/complex search; strip nested "
                      "nodes so regions partition O_Φ.",
            "predict": "strip_nested([root, child]) → [root] only."},
        8: {"tags": ["routing", "tree-structure"],
            "action": "A key ancestor has cover hits under ≥2 children; the bridge "
                      "fixture needs the ancestor edge to reach region B.",
            "predict": "whether a walk from a1 reaches b1 without the bridge."},
        9: {"tags": ["exactness"],
            "action": "dylan_query: cover → graph_set (with key ancestors) → "
                      "multi-graph search; recall 1.0 on QUERIES.",
            "predict": "recall for q_cont_12."},
        10: {"tags": ["cost-model", "lifecycle"],
             "action": "Rebuild iff |O_G|/|O_u| > τ; threshold ledger cheaper than "
                       "eager rebuild-every-insert.",
             "predict": "needs_rebuild(16, 4, tau=4) — False; (16, 3) — True."},
        11: {"tags": ["plumbing"],
             "action": "Capstone: build_trie → materialize → dylan_query; every "
                       "fixture query hits recall 1.0 vs exact gold.",
             "predict": "all_recall_one on prove()."},
    },
}


# Course-level metadata: what it is, roughly how long, and what it leads into.
# `order` gives the built-in recommended path; prereq tags drive review prompts.
COURSE_INFO = {
    "compiler-and-vgpu": {
        "title": "Compiler and Virtual GPU",
        "blurb": "Build a CPU, a GPU and a compiler for both, until one program draws "
                 "the same picture on each: assembler, parser, register allocation, "
                 "and lanes that disagree.",
        "level": "advanced",
        "order": 7,
    },
    "autograd-from-scratch": {
        "title": "Autograd From Scratch",
        "blurb": "Your own engine for slopes: numbers that remember how they were "
                 "made, one walk back for all of them, the same for whole arrays, "
                 "and at the end a small GPT that learns to sort.",
        "level": "intermediate",
        "order": 9,
    },
    "blockchain-from-scratch": {
        "title": "Blockchain From Scratch",
        "blurb": "A small Bitcoin that grows until five computers agree on who has "
                 "how much: signatures, coins, proof of work, branches, a network, "
                 "and a thief who tries to pay twice.",
        "level": "intermediate",
        "order": 8,
    },
    "tcp-ip-from-scratch": {
        "title": "TCP/IP From Scratch",
        "blurb": "The network stack of a computer, from the bytes on the cable to a "
                 "page for the real curl: frames, packets, routers, and a TCP that "
                 "survives losses and finds out how fast a line is.",
        "level": "advanced",
        "order": 10,
    },
    "concurrent-servers-from-scratch": {
        "title": "Concurrent Servers From Scratch",
        "blurb": "A server that speaks the language of Redis, built four times: for "
                 "one client after the other, with threads, on an event loop, and "
                 "with async and await made by hand. The real redis-cli talks to it.",
        "level": "intermediate",
        "order": 11,
    },
    "distributed-training-from-scratch": {
        "title": "Distributed Training From Scratch",
        "blurb": "Train one small GPT on many machines: all-reduce, DDP, ZeRO and "
                 "FSDP, tensor and pipeline parallel. Every way must give the same "
                 "numbers as one machine, also when a machine dies.",
        "level": "advanced",
        "order": 12,
    },
    "two-gpus-from-scratch": {
        "title": "Two GPUs From Scratch",
        "blurb": "Two real GPUs that differ, on PCIe: measure the link and each card, "
                 "then share the work by speed and by memory. The checks need no GPU; "
                 "bench.py runs your functions on your cards.",
        "level": "advanced",
        "order": 13,
    },
    "infrastructure-from-scratch": {
        "title": "Infrastructure From Scratch",
        "blurb": "One link shortener that grows until it survives a dead database and "
                 "an abusive client: cache, connection pool, rate limits, circuit "
                 "breaker, quorums.",
        "level": "intermediate",
        "order": 6,
    },
    "llm-from-scratch": {
        "title": "LLM From Scratch",
        "blurb": "Build one program that grows from splitting text into bytes to a "
                 "small GPT you train in seconds: BPE tokenizer, sampling, a bigram "
                 "baseline, attention, rotary positions, a transformer, AdamW, and "
                 "generation with a KV cache. Then clean a small web as FineWeb "
                 "does, and measure what each filter is worth.",
        "level": "foundation",
        "order": 1,
    },
    "context-caching": {
        "title": "Context Caching From Scratch",
        "blurb": "Wire those mechanisms into a tiny transformer, then page, "
                 "prefix-share and evict KV cache without changing the output.",
        "level": "intermediate",
        "order": 2,
    },
    "contextcite": {
        "title": "ContextCite From Scratch",
        "blurb": "Replicate the NeurIPS 2024 paper: ablate sources, fit a LASSO "
                 "surrogate, and attribute which context caused an answer.",
        "level": "intermediate",
        "order": 3,
    },
    "dynamo-paper": {
        "title": "Dynamo From Scratch",
        "blurb": "Amazon's SOSP 2007 paper: consistent hashing, vector clocks, "
                 "N/R/W quorums, hinted handoff, Merkle anti-entropy, gossip.",
        "level": "intermediate",
        "order": 4,
    },
    "aws-from-scratch": {
        "title": "AWS From Scratch",
        "blurb": "Toy IAM, S3, SQS, DynamoDB, Lambda, SNS, KMS and VPC, plus a "
                 "capstone that wires them and breaks them on purpose.",
        "level": "intermediate",
        "order": 5,
    },
    "data-curation-from-scratch": {
        "title": "Data Curation From Scratch",
        "blurb": "The dataset before the trainer: exact and MinHash/LSH dedup, "
                 "benchmark contamination, quality rules, an exact token mixture, "
                 "and a verifier that filters synthetic reasoning traces.",
        "level": "intermediate",
        "order": 31,
    },
    "cicd-from-scratch": {
        "title": "CI/CD From Scratch",
        "blurb": "The path from a commit to production: the pipeline as a "
                 "graph, content-addressed build caching, artifacts promoted "
                 "by digest, feature flags, canary analysis with automatic "
                 "rollback, error-budget burn alerts, and safe migrations.",
        "level": "intermediate",
        "order": 34,
    },
    "vector-index-from-scratch": {
        "title": "Vector Index From Scratch",
        "blurb": "Exact search first, then IVF, HNSW, int8 and metadata filters, "
                 "each measured in recall, work, time, bytes per vector and build time.",
        "level": "intermediate",
        "order": 38,
    },
    "rag-from-scratch": {
        "title": "RAG From Scratch",
        "blurb": "Chunking, TF-IDF, BM25, rank fusion, a reranker, citations, tenant "
                 "isolation and generation, with a diagnosis of where each wrong "
                 "answer got lost.",
        "level": "intermediate",
        "order": 39,
    },
    "gemm-from-scratch": {
        "title": "GEMM From Scratch",
        "blurb": "One matrix multiplication, made fast one change at a time, in C: "
                 "the loop order, tiles, a block of sums in registers, AVX2 by hand, "
                 "packed panels, threads, then a bigger block, measured against "
                 "OpenBLAS. Needs gcc and an x86 CPU with AVX2.",
        "level": "advanced",
        "order": 37,
    },
    "docker-from-scratch": {
        "title": "Docker From Scratch",
        "blurb": "A container taken apart: layers and whiteouts, the overlay "
                 "mount, the build cache and why Dockerfile order matters, "
                 "pull by digest, PID 1 and namespaces, CPU throttling and the "
                 "OOM killer, capabilities, health checks and docker run.",
        "level": "intermediate",
        "order": 36,
    },
    "terraform-from-scratch": {
        "title": "Terraform From Scratch",
        "blurb": "Infrastructure as code from the inside: references and the "
                 "dependency graph, known-after-apply, plan with update against "
                 "replace, apply that records every step, the state file with "
                 "its lock and serial, drift, import and move.",
        "level": "intermediate",
        "order": 35,
    },
    "kubernetes-from-scratch": {
        "title": "Kubernetes From Scratch",
        "blurb": "The control plane as code: quantities, selectors, the "
                 "scheduler, probes, the ReplicaSet loop, rolling updates with "
                 "maxSurge and maxUnavailable, the autoscaler, disruption "
                 "budgets, and one reconcile pass that ties them together.",
        "level": "intermediate",
        "order": 33,
    },
    "deploy-and-debug": {
        "title": "Deploy & Debug",
        "blurb": "Capacity math, percentiles, SLOs and error budgets, root-causing "
                 "injected faults from metrics, and safe rollout.",
        "level": "intermediate",
        "order": 6,
    },
    "dylan-from-scratch": {
        "title": "DYLAN From Scratch",
        "blurb": "Label-filtered ANNS (arXiv:2611.12539): frequency trie, selective "
                 "graphs, key-ancestor bridges, threshold rebuilds — after B2's HNSW.",
        "level": "intermediate",
        "order": 12,
    },
}


def builtin_projects():
    """Project directories the coach knows a built-in curriculum for."""
    return list(CURRICULUM)
