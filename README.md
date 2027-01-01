# forja

A collection of from-scratch implementations of various systems and projects for learning purposes.

**New here? Read [PHILOSOPHY.md](PHILOSOPHY.md)** — what this repo is for, and the three
principles every directory follows: design choices named as problem-solving decisions,
MVP-then-complicate driven by limit cases, and verification you can run.

**Learning Agent Infra? Read [AGENT-INFRA.md](AGENT-INFRA.md)** — the twelve-area skill list this repo's phase J is being built from.

**Wondering what to read outside this repo? [EXTERNAL-RESOURCES.md](EXTERNAL-RESOURCES.md)**
catalogues the roadmaps, communities and blogs that pair with these courses — as pointers,
never substitutes for building.

**Curious about hierarchical and conceptual models — Funnel/BLT/H-Net, HRM/TRM,
DreamCoder, Coconut, causal invariance? [HIERARCHICAL-MODELS.md](HIERARCHICAL-MODELS.md)**
audits what this repo covers against the full list, and proposes the five from-scratch
courses (and their checkable invariants) that close the gaps.

**Distributed systems (practitioner path)? Read [DISTSYS.md](DISTSYS.md)** — Kyle Kingsbury’s outline (`tutorials-reference/distsys-class/`) mapped onto forja modules and the CRDT/clocks/gossip gaps.

## codecraft — the adaptive course runner

**[codecraft/](codecraft/)** turns this repo into your own CodeCrafters. It runs any
course's `check.py`, remembers every attempt, classifies how you got stuck (the same
failure three times vs. three different failures get different advice), and tunes the
nudge, hint depth and pacing to you. It also scaffolds **new** from-scratch courses you
author yourself.

**Start here — Anyformat prep track** (AWS → infra → LLM → evals → agents):

```bash
./forja track                              # where you are on the track
./forja smoke aws-from-scratch             # stage 0: environment green
./forja guide aws-from-scratch 1           # CodeCrafters-shaped stage page
./forja test aws-from-scratch --stage 1    # run the tester (alias of cz run)
./forja guides --write                     # regenerate START.md + stages/
```

```bash
cz run llm-from-scratch       # run any course, get coached (cz = the CLI shim)
cz path                       # the ordered plan, with progress
cz dag                        # the dependency DAG: what must come first
cz stage llm-from-scratch 5   # one stage: what to write, what the tester costs
python3 codecraft/cli.py new my-course --title "Build X" --stages 3
```

`forja` and `cz` both forward to `python3 codecraft/cli.py`. See
[codecraft/README.md](codecraft/README.md).

## Projects still to build

The registry (`codecraft/path.py`) tracks 115 rows; **50 are built and graded**
(`cz run <course>`), 5 are legacy salvage rows, and **34 are queued
to build or port** — the list below is that queue, rendered from the registry
so it cannot drift from `cz dag`. Every row names its course slug, what it is,
and what must exist first; `python3 codecraft/cli.py stage <slug>` prints the
full brief for any of them. The capstone of the machine stack is **G10, a
bootable OS in C end to end** — bootloader to shell, drivers against the
hardware, the judge QEMU — **G11** turns La Rocca's 18-chapter algorithms book
into one graded course, **G12** is a real single-file database that `sqlite3`
itself opens (pages, B-trees, WAL — from the recovered codecrafters corpus),
and **G13** builds the regex engine twice (Thompson NFA vs backtracking) so
grep, tail and the shell get their patterns from somewhere.


| Slot | Course | One line | After |
|---|---|---|---|
| G7 | `shell-from-scratch` | A line of text becomes a process tree over the OS course's kernel: expansion order, fork/exec/wait, pipes as a descriptor table, jobs and signals, a session replayed byte for byte | G4 |
| A9 | `deep-learning-from-scratch` | The CS231n + CS224d families as arithmetic over the autograd engine: convolution and its transpose, pooling gradients as argmax routing, a net trained against a planted filter, then RNN unrolls, BPTT with the vanishing gradient as a number, word vectors from PMI, seq2seq, and the attention bridge to A2's transformer | A8 |
| G8 | `runtime-from-scratch` | Stack machine with frames, then mark-sweep, RC, tri-colour incremental, nursery and copying collection — never collecting a reachable object | G3, G4 |
| G9 | `coreutils-from-scratch` | grep, tail, sort, wc and a gap-buffer editor, judged byte-for-byte against the real ones | — |
| H5 | `query-engine-from-scratch` | SQL subset parsed, planned, executed over pages and a B+tree, transactions as a log | G4 |
| H6 | `consensus-from-scratch` | Raft on five simulated nodes; linearizability is the judge | J3, I9 |
| H7 | `compression-from-scratch` | Huffman, LZ77, LZ4, DEFLATE, FSE/ANS; the provided decoder and the ratio are the judge | — |
| H8 | `failover-from-scratch` | Two regions, promotion, RTO/RPO measured by a drill | A6, H6 |
| I2 | `inference-physics-from-scratch` | A cost model predicting TTFT/ITL from config alone, checked against traces | A2, I1 |
| I3 | **ready** — `serving-scheduler-from-scratch` | Continuous batching, chunked prefill, the starvation curve | I2, A3 |
| I6 | `kernels-from-scratch` | Tiling, online softmax, a Triton-shaped IR, fusion proven bit-identical | G1, I2 |
| I7 | `distributed-inference-from-scratch` | Sharding one model across N simulated ranks; the comms volume measured | I3, I9 |
| I8 | `speculative-decoding-from-scratch` | Draft-target acceptance-rate math, the 2x claim made checkable | I2 |
| I10 | `gpu-scheduling-from-scratch` | MIG slices, spot preemption, the cost model that makes an idle H100 a bug | A7, I3 |
| I11 | `ai-gateway-from-scratch` | Complexity routing, SLOs, the percentile pipeline, cost accounting | A7, I5 |
| I12 | `inference-benchmark-from-scratch` | Capture config, sweep knobs, pin cost per token to a price | F1, I3 |
| I13 | `serving-cluster-from-scratch` | Bring-up order, liveness/readiness, drain, rolling upgrade, the cluster's own report | I3, I7, I10 |
| I14 | `weight-delivery-from-scratch` | Cold start as a storage problem: digests, prefetch, CDN keyed by digest | I3, I7 |
| K2 | `prompt-ops-from-scratch` | Prompts and model choices as versioned artifacts: shadow mode, rollout gate, cost kill-switch | E1, F2, J1 |
| K7 | `data-curation-from-scratch` | The dataset before the trainer: MinHash/LSH dedup with the near pair clustered and the merely similar passed, a calibrated quality classifier, domain weighting as a measured mixture, a scaling-law fit checked on the held-out fold, and a synthetic trace pipeline where only verifier-accepted output survives — rejection rate named per batch | A2, C1 |
| K8 | `reward-modeling-from-scratch` | The preference signal as arithmetic: a reward head trained by pairwise logistic loss over A8's exact engine, rejection sampling and best-of-n measured against the true score, DPO compared to the RL outcome, the reward-hacking gap measured rather than asserted, and the KL leash that bounds it | K4, A8 |
| K9 | `agent-optimization-from-scratch` | The optimizer loop around a multi-stage program: versioned prompt artifacts, bootstrapped few-shot selection, MIPROv2-style coordinate ascent, reflective prompt editing (TextGrad/GEPA), and the optimized-vs-baseline decision held against a noise measure | C2, C1, A8 |
| Q1 | **ready** — `mechinterp-from-scratch` | The transformer opened up over a provided tiny trained model: linear probes with the control task, superposition and interference, logit lens, the induction head found by ablation and activation/path patching, a circuit mapped with causal scrubbing, a toy SAE scored by sparsity and reconstruction, and steering that moves behaviour without collapsing accuracy | A8, A2 |
| K3 | `memory-engine-from-scratch` | The three memory tiers as data structures, recall measured | E1, B2 |
| K4 | `fine-tuning-from-scratch` | LoRA and DPO over the autograd engine; the decision defended against a number | A8, C1 |
| L4 | `git-from-scratch` | A `.git` directory real `git` reads: fsck and log are the judge | G4 |
| M0 | `credit-origination-from-scratch` | The loan before it exists: affordability, scorecard, rating, price, covenant, approval | — |
| M2 | **ready** — `irb-capital-from-scratch` | IRB formula in integer arithmetic, downturn vs best-estimate LGD, the two-books reconciliation | M1 |
| M3 | **ready** — `collections-workout-from-scratch` | Dunning state machine, forbearance, the waterfall, workout, write-off vs cash | M1 |
| M4 | `bank-pl-from-scratch` | Interest, transfer price, provisions, RAROC, economic profit per loan | M1, M3 |
| M5 | **ready** — `distressed-debt-from-scratch` | The claim bought below par, valued three ways, IRR in basis points | M1, M3 |
| M6 | **ready** — `lbo-model-from-scratch` | The buyout as arithmetic that holds or does not: sources and uses to the cent, the debt waterfall with covenants that cannot quietly breach, the five-year build, and the returns decomposition — leverage vs growth vs multiple expansion, each named — with the sensitivity grid where the downside case must show its covenant breach | M1, M3 |
| M7 | **ready** — `sas-lgd-from-scratch` | LGD en SAS, de lo simple a lo complejo y un mecanismo por etapa: LGD simple, EAD con CCF, MRP con `RETAIN`, gastos añadidos y repercutidos, `MERGE` uno a uno, recuperación neta con topes, descuento de flujos, garantía con recorte, contagio del garante, cura contra castigo y LGD de cartera ponderada por EAD — cada etapa es un `DATA` step o `PROC` que el corrector ejecuta | — |
| G12 | `sqlite-from-scratch` | A real single-file database `sqlite3` itself opens: header and schema table, table B-trees page by page (varints, overflow, freelist), the record format, then the WAL and the commit crash-safe — the judge is sqlite3 reading what you wrote | G9 |
| G13 | `regex-from-scratch` | The engine built twice: Thompson's construction to an NFA in linear time, then backtracking with its catastrophic cases exposed by the work counter; classes, anchors, groups, backreferences — and grep -E re-derived from your own engine | — |
| N1 | **ready** — `blockchain-from-scratch` | A small Bitcoin that grows one function at a time: fingerprints, a tree of fingerprints, signatures, coins, proof of work, branches, a pool, a network of nodes, and a thief who tries to pay twice | — |
| N2 | `dapp-from-scratch` | Bytecode VM with gas, a toy contract language and ABI, the dApp front end that never trusts the chain | N1 |
| N3 | `physics-engine-from-scratch` | Contacts, LCP solver, MJCF subset — then differentiable simulation via A8, checked against finite differences | A8 |
| N4 | `cryptography-from-scratch` | The number theory applied until it encrypts something: extended Euclid, Miller-Rabin, CRT as a measured speedup, RSA with the correctness proof derived and the textbook-RSA-is-broken list, Diffie-Hellman and the discrete-log table, then GF(2^8) and the AES S-box derived from the multiplicative inverse | G5 |
| N5 | `qr-codes-from-scratch` | Coding theory with a camera as the judge: GF(2^8) from the QR primitive polynomial, Reed-Solomon encoding and the syndrome decoder with Berlekamp-Massey, erasure correction, block interleaving, the eight masks scored by the penalty rules, BCH-protected format info — and a real phone as the final judge | — |
| N6 | **ready** — `rasterizer-from-scratch` | The rasterization pipeline exact end to end: Bresenham's integer error, edge functions and barycentric fill with the top-left tie rule, a z-buffer whose exact depth decides every tie by `==`, transforms, clipping, painter-vs-z-buffer, lattice texture sampling, and the exact quadratic ray tracer — the frame compared pixel-for-pixel | N3 |
| O13 | `agent-privacy-from-scratch` | The gateway between agent and world: PII tokenized before the context window and restored after, per-agent least privilege, OAuth2 machine identities with scoped time-limited tokens, the HITL approval gate, and the sanitizer at the agent-to-agent seam | C2, D1, J2, N4 |
| O14 | `grammar-decoding-from-scratch` | Enforcement where 'please don't' cannot reach: a CFG compiled to a per-step token mask that provably never masks a valid continuation, JSON-schema and regex compiled to grammars, the token-boundary straddle, and schema-validity measured at exactly 1 against the unconstrained baseline | A2, H2 |
| G10 | `custom-os-from-scratch` | **The capstone**: a bootable x86-64 kernel in C and a userland end to end — bootloader handoff, GDT/IDT, PIT/APIC, paging, interrupts, the real scheduler, syscalls across the ring, drivers written against the hardware itself (PS/2, ATA, PCI, e1000/virtio), a filesystem, an ELF loader running G5-compiled programs, and G7's shell on your own kernel; QEMU is the judge, the real machine the honest one; arm64 port the second half | G4, G5 |
| G11 | **ready** — `advanced-dsa-from-scratch` | The heap ladder and what it is for, one mechanism per stage: binary heap, d-way heap with a position map, the Fibonacci heap in three stages (lazy merge, consolidation, cascading cut), Dijkstra priced on all three heaps, union-find counted in finds judging Kruskal's MST, the trie's lexical autocomplete, an LFU cache whose eviction is one (frequency, age) order, and a k-d tree verified against a linear scan by its visit counter — then an audit that fails any work bar left unmeasured (10 graded stages, 29/29 mutations caught) | — |
| G14 | `reverse-engineering-from-scratch` | Reading a program you have no source for: ELF/PE parsed until `readelf` agrees, x86-64 disassembly with its length-decoding traps, CFG recovery by linear sweep vs recursive descent, the decompiler lift and what it gets wrong, then ptrace, breakpoints and the syscall trace; capstone — find, understand and write up a stripped binary's licence check, every claim checked against the estate's ground truth | G3, G5 |

Two rows are marked **port first** rather than author: H2 (inference/serving
material exists on a branch) and I5 (quantization, same). Before authoring any
of the above, check the branch table in [codecraft/ROADMAP.md](codecraft/ROADMAP.md#saving-what-other-branches-already-did).

## Directory Structure
### Low-Level Systems (C/C++)
- **[c-compiler/](c-compiler/)** - C compiler implementation in C
  <sub>🔄 **needs checker** — templates + solutions (~3.3k lines) · slot G5</sub>
- **[quantum-computing-lang/](quantum-computing-lang/)** - Quantum computing language and simulator (like Qiskit) in C
  <sub>🔄 **needs checker** — templates + solutions (~0.4k lines), no `check.py` · slot G6</sub>
- **[cryptographic-library/](cryptographic-library/)** - Cryptographic primitives (SHA-256, ECDSA, etc.) in C
  <sub>🔄 **needs checker** — templates + solutions (~0.4k lines), no `check.py` · slot G6</sub>
- **[bash-from-scratch/](bash-from-scratch/)** - Unix shell/terminal implementation
  <sub>🔄 **needs checker** — templates + solutions (~0.5k lines) · superseded by G7 `shell-from-scratch` (to author): port, don't re-invent</sub>
- **[http-server/](http-server/)** - HTTP server implementation
  <sub>🔄 **needs checker** — templates + solutions (~0.5k lines) · slot G6</sub>
- **[dns-server/](dns-server/)** - DNS server implementation with UDP networking and protocol parsing
  <sub>🔄 **needs checker** — templates + solutions (~0.8k lines) · slot G6</sub>
- **[communication-protocols/](communication-protocols/)** - Serial & parallel communication protocol implementations: UART/USART, SPI, I2C, CAN bus, RS-232/RS-485 (with Linux spidev/i2c-dev/SocketCAN hardware support)
  <sub>🔄 **needs checker** — templates + solutions (~3.1k lines) · slot G6</sub>

### Algorithms & Data Structures
- **[advanced-dsa-from-scratch/](advanced-dsa-from-scratch/)** - Ten graded stages on the heap ladder and what it is for, judged by work counters over a provided fixture world (`graphs.py`, standard library only, no `random`, no clock, no float): the binary heap's array layout and two counted sifts, the d-way heap generalising them (children `D*i+1..D*i+D`, parent `(i-1)//D`, a shared position map for decrease-key), the Fibonacci heap in **three separate stages** — the O(1) lazy union on one circular root ring, consolidation that buckets roots by degree from the watermark, and the cut rule whose cascade is pinned as `(cuts, cascades) == (3, 1)` with potential `8 → 6` — Dijkstra run on all three heaps with each engine's own ledger (17 lazy pops, 7 skipped stale entries, 25 d-ary comparisons, 10 Fibonacci pops with no duplicates), union-find with union by rank and iterative compression counted in finds (`24 finds / 40 path steps`) judging Kruskal's MST, a trie whose autocomplete is the prefix's subtree in lexical order, an LFU cache whose eviction is one `(frequency, age)` total order (`('c','b','d')` on the fixed script), and a capstone k-d tree that must beat the linear scan by its counted visits (`62 of 150`) — closing with an audit that reads every `WORK_BARS` entry and refuses a bar with no measurement behind it (10 graded stages via `python3 codecraft/cli.py run advanced-dsa-from-scratch`, 29/29 planted mutations caught)
  <sub>✅ **ready** — graded course · slot G11</sub>

### Networking (C)
- **[toralizer/](toralizer/)** - SOCKS proxy over the Tor network in C (non-blocking I/O, control protocol)
  <sub>🔄 **needs checker** — templates + solutions (~0.6k lines) · slot G6</sub>
- **[firewall-from-scratch/](firewall-from-scratch/)** - Packet filtering firewall with raw sockets, protocol parsing, and rule-based filtering
  <sub>🔄 **needs checker** — templates + solutions (~1.4k lines) · slot G6</sub>


### GPU Programming & Parallel Computing
- **[cuda-from-scratch/](cuda-from-scratch/)** - CUDA parallel programming from basics to neural networks on GPU
  <sub>🔄 **needs checker + GPU** — templates + solutions (~3.8k lines) · slot G2</sub>
- **[compiler-and-vgpu/](compiler-and-vgpu/)** - Two simulated machines and a compiler that draws one picture on both, in 56 one-function stages: 32-bit instructions, a CPU, a two-pass assembler, a recursive-descent parser, code generation, linear-scan register allocation with spilling, and a GPU whose lanes share one program counter, with divergence for `if` and `while`. Each result is checked by running your code (`python3 check.py`, `python3 run.py`)
- **[gemm-from-scratch/](gemm-from-scratch/)** - One matrix multiplication in C, made faster one change at a time in 16 one-function stages: three loops, the order i, k, j, tiles, a 4 x 8 block of sums, the same block in AVX2 by hand, packed panels, OpenMP threads, a 6 x 16 block. `check.py` compiles your `gemm.c` and names what is wrong; `bench.py` measures each version against OpenBLAS. Needs gcc on Linux and an x86 CPU with AVX2. The GPU half, up to cuBLAS, is next.
  <sub>✅ **ready** — graded course</sub>

### Functional Programming & Formal Verification
- **[haskell-projects/](haskell-projects/)** - Various projects to learn Haskell
  <sub>🔄 **needs checker** — code exists (~4.3k lines), no registry slot</sub>
- **[lean-proofs/](lean-proofs/)** - Mathematical proofs in Lean, progressing toward Galois theorem
  <sub>🔄 **needs checker** — proofs exist (~7.2k lines), no registry slot</sub>
- **[skill-tree/](skill-tree/)** - Dependency graph of 38 math and pattern-recognition skills (Mathematics for ML, Axler, Trefethen & Bau, Blitzstein & Hwang, Boyd, Bishop PRML), each with prerequisites, acceptance criteria and limit cases, validated by `tree.py`; modules are built into [math/](math/) following `.claude/skills/skill-tree-worker`
  <sub>✅ **ready** — own validator (`test_tree.py`)</sub>
- **[math/](math/)** - Graded modules for the skill-tree nodes in the repo's template + `check.py` + `solutions/` format, mutation-tested by planted bugs
  <sub>✅ **ready** — 37 graded modules with checkers</sub>

### Machine Learning & MLOps
- **[distributed-training/](distributed-training/)** - Distributed training systems (data parallelism, model parallelism, multi-node training)
  <sub>🔄 **needs checker** — partial code (~0.6k lines) · superseded by H1 (ready): port leftovers only</sub>
- **[ml-in-production/](ml-in-production/)** - Production ML systems (model serving, monitoring, A/B testing)
  <sub>🔄 **needs checker** — partial code (~0.4k lines), no registry slot</sub>
- **[mlops/](mlops/)** - MLOps pipelines (experiment tracking, CI/CD, feature stores)
  <sub>🔄 **needs checker** — minimal code (~0.3k lines), no registry slot</sub>
- **[ml-inference/](ml-inference/)** - High-performance inference (optimization, quantization, edge deployment)
  <sub>🔄 **needs checker** — partial code (~0.4k lines) · absorbed by phase I (H2/I3/I5)</sub>

### Generative AI & Deep Learning
- **[diffusion-models/](diffusion-models/)** - Diffusion models from scratch (DDPM, DDIM, U-Net, image generation like Stable Diffusion)
  <sub>🔄 **needs checker** — templates + solutions (~1.1k lines) · slot H3</sub>
- **[deepfake-creation/](deepfake-creation/)** - Deepfake generation techniques (face swapping, reenactment, First Order Motion Model, Wav2Lip)
  <sub>🔄 **needs checker** — templates + solutions (~0.7k lines) · slot H3</sub>
- **[deepfake-detection/](deepfake-detection/)** - Deepfake detection methods (CNN-based, temporal analysis, frequency domain, biological signals)
  <sub>🔄 **needs checker** — templates + solutions (~0.9k lines) · slot H3</sub>

### ML Infrastructure & Serving
- **[sgl-lang/](sgl-lang/)** - Structured Generation Language (SGL) for LLMs - constrained generation, grammar enforcement, compilation
  <sub>✎ **to author** — README-only, nothing built · slots I3/I6</sub>
- **[tensorrt-inference/](tensorrt-inference/)** - TensorRT-style inference engine - graph optimization, quantization, kernel auto-tuning
  <sub>✎ **to author** — README-only · slot I5 (port from branch first)</sub>
- **[serving-scheduler-from-scratch/](serving-scheduler-from-scratch/)** - Static → dynamic → continuous batching, chunked prefill, and the starvation curve (prefill-first vs decode-first) on an integer token-budget simulator (10 graded checks via `python3 check.py`)
  <sub>✅ **ready** — graded course · slot I3</sub>
- **[vllm-engine/](vllm-engine/)** - vLLM serving engine - PagedAttention, continuous batching, high-throughput LLM serving
  <sub>✎ **to author** — README-only · PagedAttention / engine guts (I3 scheduler is the course above)</sub>
- **[context-caching/](context-caching/)** - LLM context caching from scratch on a tiny pure-Python transformer: KV cache, block-hash and radix-tree prefix caching, paged KV blocks with copy-on-write, semantic response caching, and cache-aware request routing (16 graded checks via `python3 check.py`)
  <sub>✅ **ready** — graded course</sub>
- **[contextcite/](contextcite/)** - ContextCite (NeurIPS 2024) replicated from scratch: context attribution by ablating sources and fitting a sparse LASSO surrogate - source partitioning, logit-probability scoring, coordinate-descent LASSO, held-out LDS evaluation, and the paper's three applications (14 graded checks via `python3 check.py`)
  <sub>✅ **ready** — graded course</sub>

### LLM Engineering & Retrieval
- **[llm-from-scratch/](llm-from-scratch/)** - One program that grows from bytes to a small GPT, in 180 one-function stages: a BPE tokenizer, sampling, a bigram baseline that writes the first text, attention and rotary positions on plain lists, then a NumPy transformer, AdamW training that beats the bigram on unseen text in seconds, and generation with a KV cache. Then the data, as FineWeb, DCLM and Lee et al. make it: C4 and Gopher rules, a Bloom filter and a suffix array against copies, test lines taken out, a small judge that keeps the best pages, and training runs that show what each step is worth. Then the heads that keep less: GQA, MQA, MLA, DeepSeek's sparse attention, sliding windows and FlashAttention's tiles, each trained and compared. Then post-training on 100 sums: SFT with an answer mask, Bradley-Terry and DPO (and how DPO alone breaks the model), RLVR with GRPO, PPO's clip and DeepSeekMath's KL. Then the whole way as one chain: the refined web pretrains a model that is tuned with replay and reinforced, and forgetting is measured. Then experts with DeepSeek V3's balancing bias, multi-token prediction and a looped block with early exit, each measured against the dense model. Then five ways of giving positions tested at twice the length, a mini Chinchilla, and a Decision Transformer Then perplexity, cosine and WSD schedules, int8/int4 quantization with groups, LoRA against full SFT, RLHF with a reward model, GAE and PPO (and how PPO over-optimises a learned reward), and speculative decoding that keeps the big model's exact text (180 graded stages via `python3 check.py`)
  <sub>✅ **ready** — graded course</sub>
- **[rag-from-scratch/](rag-from-scratch/)** - Retrieval-augmented generation from the parts up, one function per stage: chunking with exact offsets and an experiment on chunk size and overlap, TF-IDF, BM25, reciprocal rank fusion, a pointwise reranker with MRR, citations checked against the text, tenant isolation, generation with a fake deterministic LLM, and a diagnosis of where each wrong answer got lost (35 graded stages via `python3 rag-from-scratch/check.py`)
  <sub>✅ **ready** — graded course</sub>
- **[agentic-retrieval-from-scratch/](agentic-retrieval-from-scratch/)** - Retrieval that checks itself, over a provided contract corpus that *is* the ground truth (`corpus.py`, `meter.py`; standard library only, no float, no clock, no randomness, no library statistics): chunk a document into its numbered clauses with their cross-references and name the duplicate and the skip, size the index of a ten-million-document estate against a memory budget, score lexically and semantically and fuse the two rankings, make a reranker earn its place against the noise, rewrite a question whose referent lives only in the conversation, critique what came back before believing it, decide grounded-or-abstain with a citation for every claim, run the loop under a budget that s…
  <sub>✅ **ready** — graded course</sub>
- **[credit-lifecycle-from-scratch/](credit-lifecycle-from-scratch/)** - A loan's whole life as numbers, over a provided bank whose own records are the answer key (`book.py`, `dates.py`, `rules.py`; integer basis points and cents only, no float, no library, no clock): the contractual schedule and the effective interest rate that discounts it, the days past due and the new definition of default with its materiality threshold and its cure period, PD from the book's own rating migration matrix and the lifetime PD built from it, LGD from the recovery cash flows discounted to the default date, the drawn and undrawn balance and the credit conversion factor estimated on the book's own defaults, the expected credit loss with its horizon and its scenarios, IFRS 9's three stages, and the reconciliation of accounting provision with IRB capital (5 ready siblings: M2 irb-capital, M3 collections-workout, M5 distressed-debt, M6 lbo-model all built from M1's world)
  <sub>✅ **ready** — graded course · siblings M2/M3/M5/M6 also ready</sub>
- **[irb-capital-from-scratch/](irb-capital-from-scratch/)** - IRB regulatory capital in integer arithmetic from M1's world (`book.py`, `dates.py`, `rules.py`, `irb.py`; basis points everywhere, no float): PIT vs TTC split, correlation R per asset class, the maturity adjustment, K as the exact series, normal quantile as tabulated data, downturn LGD with the multiplier and collateral haircut, best-estimate LGD vs the downturn floor, BE-EAD with CCFs, the output floor phased in, and the reconciliation of IFRS 9 provision with IRB capital from the same world (10 checks, 21/21 mutations)
  <sub>✅ **ready** — graded course · M2</sub>
- **[collections-workout-from-scratch/](collections-workout-from-scratch/)** - A loan's collections life as numbers, over M1's book and the bank's own operations (`book.py`, `workout.py`; integer cents and basis points, no float): delinquency state (dunning state machine), forbearance (restructure, term extension, capitalisation), cure rate and re-default, the collections waterfall over cash, the workout (collateral sale), settlement and write-off, discounted LGD, and the per-loan story capstone (10 checks, 23/23 mutations)
  <sub>✅ **ready** — graded course · M3</sub>
- **[distressed-debt-from-scratch/](distressed-debt-from-scratch/)** - Distressed debt from the buy side over M1's borrower and `claims.py` (integer cents, basis points, no float): the capital structure waterfall, the distressed claim bought below par, the restructuring exchange and maturity extension, the absolute-priority break and violations, claim valued three ways (expected recovery, Merton, comparables), entry price, implied IRR, the hold decision against carry, and the thesis audited against what happened (10 checks, 21/21 mutations)
  <sub>✅ **ready** — graded course · M5</sub>
- **[lbo-model-from-scratch/](lbo-model-from-scratch/)** - Leveraged buyout over M1's amortisation and M3's workout realism (`estate.py`; cent arithmetic, basis points, no float): sources and uses balanced to the cent, the debt schedule waterfall with tranches, covenant leverage as data, the operating build from revenue to free cash flow, exit on the realised multiple, returns decomposition (leverage vs growth vs multiple), the sensitivity grid with the breach visible, and the sponsor's memo audited line by line (10 checks, 33/33 mutations)
  <sub>✅ **ready** — graded course · M6</sub>
- **[sas-lgd-from-scratch/](sas-lgd-from-scratch/)** - LGD calculada en SAS, de lo simple a lo complejo, una decisión por etapa y una tabla de entrada por etapa (`sasmini.py`, `world.py`; céntimos y puntos básicos, sin float): LGD simple como pérdida sobre EAD, EAD con CCF, MRP acumulado con `RETAIN` y `FIRST`/`LAST`, gastos añadidos sin duplicar, gastos repercutidos solo si se cobran, `MERGE` uno a uno, recuperación neta y topes 0..10000, descuento flujo a flujo, garantía con recorte y coste, contagio del garante, cura contra castigo, y LGD de cartera ponderada por EAD — cada etapa es un `DATA` step o `PROC` que el corrector ejecuta (12 checks, 12/12 mutations)
  <sub>✅ **ready** — graded course · M7</sub>
- **[blockchain-from-scratch/](blockchain-from-scratch/)** - A small Bitcoin that grows in 52 one-function stages: fingerprints and Merkle trees, signatures on the curve secp256k1, coins, proof of work, branches and which one wins, a pool, five nodes that must agree after a cut network, and a thief whose chance you calculate and then measure. Standard library only, proof of work only (`python3 check.py`, `python3 run.py`)
  <sub>✅ **ready** — graded course · N1</sub>
- **[vector-index-from-scratch/](vector-index-from-scratch/)** - Approximate nearest-neighbour search, measured against the exact answer in recall, work, wall-clock time, bytes per vector and build time: exact scan, k-means++, IVF with `nprobe`, the tuning frontier, HNSW built and walked, deletions by tombstone, int8 quantization, pre- and post-filtering on metadata, and a choice at equal recall (44 graded stages via `python3 vector-index-from-scratch/check.py`)
  <sub>✅ **ready** — graded course</sub>
- **[dylan-from-scratch/](dylan-from-scratch/)** - DYLAN label-filtered ANNS (arXiv:2611.12539): containment/overlap predicates, exact gold, pre/post/in-filter foils, frequency-ordered label trie, selective `log_size` graph materialization, disjoint cover, key-ancestor bridges, threshold rebuilds (11 graded checks via `python3 check.py`)
  <sub>✅ **ready** — graded course</sub>
- **[evals-from-scratch/](evals-from-scratch/)** - The harness that decides whether a text system got better: group-wise splits, operational rates and percentiles, deterministic assertions with three states, EM and token F1, recall@k/MRR/nDCG, an LLM judge judged in both orders, Cohen's kappa and the F1-optimal threshold, McNemar and the paired bootstrap, Holm's correction, a regression gate with per-slice floors, structured field metrics, confidence ECE, and format sensitivity with criteria identity (13 graded checks via `python3 codecraft/cli.py run evals-from-scratch`)
  <sub>✅ **ready** — graded course</sub>
- **[agents-from-scratch/](agents-from-scratch/)** - The runtime under an agent, with the model injected as a callable so every run is deterministic and offline: the tool loop and the transcript that is its state, tool schemas and argument validation, a toolbox that turns a failure into an observation, parsing what a model actually writes, retries with an injected clock and effects that cannot land twice, memory bounded by turns, a filesystem sandbox that resolves before it compares, an approval gate against content that is not a command, budgets that stop before the call that would exceed them, and a trace plus a state-based audit (10 graded checks via `python3 codecraft/cli.py run agents-from-scratch`)
  <sub>✅ **ready** — graded course</sub>
- **[mcp-from-scratch/](mcp-from-scratch/)** - A Model Context Protocol server from the bytes up (spec revision 2025-06-18, standard library only, no sockets): the JSON-RPC envelope and its error codes, stdio/SSE/HTTP framing with stdout purity, the lifecycle handshake with derived capabilities, tools and the protocol-versus-execution error split, resources and prompt templates including the one "not found" the spec pins at -32002, subscriptions/progress/cancellation where a cancelled request gets no response at all, read-only first with an allowlisted report tool, idempotency keys for a caller that retries, a confirmation dialog that shows the diff it is about to apply, and the trajectory policy plus an audit line with no clock and no payload (10 graded che…
  <sub>✅ **ready** — graded course</sub>
- **[agent-harness-from-scratch/](agent-harness-from-scratch/)** - The runtime under an agent, with the model as a callable returning an event stream (standard library only, no network, no wall clock): collect a turn from text/tool_call/usage/end events, a prompt budget recomputed from the bytes, the loop where a spent budget is an outcome instead of an exception, dispatch where an unknown tool or a bad argument is an observation the model can repair, streaming with TTFT and inter-token timings, retries that stop the moment anything was forwarded, compaction by turn that summarizes the middle and pins the system message, a trace of exactly six keys and no payloads, a process reward that grounds every step in the result before it, and a verifier plus a self-g…
  <sub>✅ **ready** — graded course</sub>
- **[benchmark-from-scratch/](benchmark-from-scratch/)** - The measurement machinery of a benchmark on top of a provided Fournier mus engine (standard library only, no network, no wall clock): gate an action so a refusal is data and not a turn, run a match with as-dealt snapshots, an engine-supplied fallback and the rails that stop a run that became about the harness, record one ground-truth decision per turn from the position the seat actually faced, link an aggression to the answer it got, tercile the strength of the hands that could bet, score aggression, bluffs and fold equity, reduce a match to piedras that survive the vaca reset, probe a declared probability with Brier, log-loss, AUC and a calibration table, gate what may be published, and play every m…
  <sub>✅ **ready** — graded course</sub>
- **[eval-framework-from-scratch/](eval-framework-from-scratch/)** - The runner under an eval, with the task set, the actors and the clock provided (standard library only, no network, no wall clock): validate a suite config and hash its effective form, resolve metric plugins before the first call, run one case per record with an error taxonomy that blames the right side, check call and clock budgets before the call instead of reporting them after, aggregate by case with the weights the suite declared, ask a judge through a cached and budgeted session that survives a position bias, write records whose bytes two runs share, gate a run with exit codes that order an invalid run before a failed gate, diff a candidate against a baseline through the noise of both, …
  <sub>✅ **ready** — graded course</sub>
- **[cpu-from-scratch/](cpu-from-scratch/)** - A CPU from scratch on a provided ISA and assembler (standard library only, no wall clock - cycles are counted): mask a word and derive the four flags, decode an encoding whose unused fields must not become operands, keep a register file whose zero register cannot be written, truncate division and take the remainder the way hardware does rather than the way Python does, address bytes with bounds and alignment checked before anything is stored, fetch, execute and record a trace where a fault is data rather than an exception, and then run the same programs on a five-stage pipeline that must retire the identical trace - stalling first, then forwarding with the one-cycle load-use stall and a branch flush - before mea…
  <sub>✅ **ready** — graded course</sub>
- **[os-from-scratch/](os-from-scratch/)** - An operating system as what you write after the hardware breaks its last promise, on a provided machine (standard library only, no clock, no randomness, no float anywhere): join a boot map's regions and derive the frames a kernel may hand out, allocate them from a bitmap that protects the frame its own bits live in and answers all or nothing, build page tables whose entries can never be read as frame numbers and whose permission bits are checked on every walk, take a fault as a word a handler decides from, refuse a pointer before anything is done with it and write the line that promises the act before the act, make a process a dict with a space, a ledger and a zombie at the end where `fork` copies frames rather th…
  <sub>✅ **ready** — graded course · absorbs `linux-from-scratch/` (kept as prose)</sub>
- **[linux-from-scratch/](linux-from-scratch/)** - A full build-your-own-Linux curriculum in fifteen phases (toolchain → boot → kernel → memory → processes → SMP → storage → userspace → drivers → networking → security → real LFS → hardware)
  <sub>📖 **prose curriculum** — no checker by design · absorbed by G4 `os-from-scratch` (ready), kept as the reading half</sub>
- **[linux-device-driver-from-scratch/](linux-device-driver-from-scratch/)** - Linux device drivers from `module_init` to `netdevice` (`kernel.py` provides the kernel side; 12 graded stages): char devices and the file_operations table, memory management, ioctl, interrupts and IRQ handlers, platform drivers and device-tree matching, sysfs attributes, wait queues, workqueues, network drivers with NAPI, and the synchronisation primitives — spinlocks, mutexes, atomics, RCU
  <sub>✅ **ready** — graded course · track P</sub>
- **[shell-from-scratch/](shell-from-scratch/)** - A shell as what a kernel looks like from the outside, over a provided machine (standard library only, no threads, no wall clock, no floats): the line, the word and the operator with quoting as part of a word's bytes, expansion in the order a shell must (parameter, tilde, split, glob, quote-removal), the descriptor table a pipeline builds before anything runs and the byte cost the machine prices it at, the process tree of fork-exec-wait with every child reaped and the status always the last command's, the job table that knows a background job from a stopped one, signals and traps where `128 + n` is a signal and never a plain status, the builtins that must not fork, lists and `&&`/`||` under the rules of `set -e`, the session replayed byte for byte against the world's own record, and the audit that answers why a status was the number it was (10 graded checks via `python3 codecraft/cli.py run shell-from-scratch`)
  <sub>✅ **ready** — graded course</sub>
- **[mechinterp-from-scratch/](mechinterp-from-scratch/)** - Mechanistic interpretability over a provided tiny two-head transformer whose every internal is the answer key (`world.py`, `exact.py`; exact rational arithmetic only, no float, no clock, no randomness, hard-argmax attention): the one-hot equality test, the logit lens read at three depths, ablation and activation patching, the A->B composition named in the weights and spliced by a path patch that re-runs the head on borrowed storage, the no-attention reimplementation that pins the circuit's three edges to their evidence, superposition and interference as exact fractions, a toy SAE that rediscovers the four features with exactly zero error, steering that moves behaviour only through the circuit and only at integer alpha, causal scrubbing over all eight keep-subsets, and the capstone audit whose every cell the checker recomputes independently (10 graded checks via `python3 codecraft/cli.py run mechinterp-from-scratch`)
  <sub>✅ **ready** — graded course · Q1</sub>

### System Design & Distributed Systems
- **[mqtt-broker-from-scratch/](mqtt-broker-from-scratch/)** - A broker whose every frame its own reader takes back (standard library only, no sockets, no threads, no wall clock, no floats): the fixed header and the variable-length integer that says how long the rest is, CONNECT and the session flags, a topic trie where `+` and `#` are matched by components and never by prefix string, SUBSCRIBE and the QoS actually granted, PUBLISH routed to real subscribers and the message retained for the next one, QoS 1 as state (the packet id, the PUBACK, the deadline that re-sends with DUP) and QoS 2 as a four-way handshake where the id may not be reused before PUBCOMP, a session that outlives the socket with its queue and its keep-alive, the last will a cut connection …
  <sub>✅ **ready** — graded course</sub>
- **[websocket-from-scratch/](websocket-from-scratch/)** - The protocol a browser speaks after an HTTP request turns into a long-lived connection, built as bytes with no sockets, no threads and no clock: the Upgrade handshake and the SHA-1 accept value, the FIN/opcode/MASK header and the shortest length encoding, the four-byte mask that is not encryption, the control-frame rules and the close codes that may actually be sent, fragmentation around the ping that interrupts it, UTF-8 validation across fragment boundaries, a streaming reader whose answer does not depend on where TCP split the bytes, and a session that answers the handshake, echoes text and binary, answers pings and closes with the code the peer is allowed to see (8 graded checks via `python3 codecraft/cli.py run websocket-from-scratch`)
  <sub>✅ **ready** — graded course</sub>
- **[concurrent-servers-from-scratch/](concurrent-servers-from-scratch/)** - A server that speaks the language of Redis, built four times in 56 one-function stages: for one client after the other, with a thread for each client, on an event loop, and with async and await made by hand. The language, the store with keys that die, and one conversation come first, and all four servers use them. Then: a scheduler whose order the check chooses, a lock, timers, sockets that are ready, limits for clients that are slow or silent, Future, Task and cancellation. Checked in a simulated world with a clock that jumps; the same code runs on real sockets, with the real `redis-cli` and `redis-benchmark`, and its answers are compared with those of the real Redis. Standard library only
  <sub>✅ **ready** — graded course</sub>
- **[tcp-ip-from-scratch/](tcp-ip-from-scratch/)** - Your own network stack in 54 one-function stages, from the bytes on the cable to a web page: frames, ARP, packets through two routers, pings, datagrams, then TCP piece by piece (handshake, data in order, goodbye, repeats, finding the speed of a slow line), many connections, and HTTP. Checked in a simulated world whose wires lose, double and mix up frames, and against the real Linux: `curl` gets a page from it, also with one frame in ten lost. Standard library only, IPv4 only
  <sub>✅ **ready** — graded course</sub>
- **[infrastructure-from-scratch/](infrastructure-from-scratch/)** - One link shortener that grows until it survives a dead database and an abusive client, in 51 one-function stages: base62 codes, an LRU cache with expiry and single flight, a connection pool, four rate limiters, health checks and a consistent-hash ring, retries with a budget, a circuit breaker, stale answers, batching, sharded counters, idempotency keys, quorum reads and writes, read repair, version vectors and capacity sums. Time is simulated, so every stage also runs in the browser; the last one, optional, uses real threads
  <sub>✅ **ready** — graded course · slot A5, superseding the 9.5k-line `system-design/` pile (kept as prose material)</sub>
- **[queue-and-workers-from-scratch/](queue-and-workers-from-scratch/)** - A scheduler as a data structure, not a thread pool (standard library only, no threads, no wall clock, no floats): typed specs that refuse a typo instead of defaulting it, admission that counts running work and refuses with `QueueFull`, priority as `(-priority, seq)` with the tie that makes two runs differ, the concurrency limit checked before a worker runs, leases that expire and hand the task and the slot back, a growing backoff on the injected clock with dead letters at the attempt budget, the water mark answered with refuse/shed/block, ageing capped so the interactive tenant survives, a record rebuilt from the run's own log, and two runs that print identical bytes (10 graded checks…
  <sub>✅ **ready** — graded course</sub>
- **[orchestration-from-scratch/](orchestration-from-scratch/)** - A big task as a graph of small ones, and the graph as data (standard library only, no threads, no model, no floats): subtasks and graphs that refuse a typo instead of defaulting it, the edge set and the waves a dependency forces with a cycle refused by naming its path, the schedule decided by the states rather than by the wave so a fast node never waits for a slow sibling, the handoff that carries exactly a child's own dependencies' accepted results each cut to the budget that dependency declared, a reviewer who can reject with a rework that carries the reason and stops at `MAX_REWORK`, one failure that skips its transitive dependents without running them, an effect held behind its approval r…
  <sub>✅ **ready** — graded course</sub>
- **[durable-execution-from-scratch/](durable-execution-from-scratch/)** - A run as a log rather than a process, on a provided disk that loses everything it was not told to sync (standard library only, no threads, no filesystem, no floats): the line and the journal that holds it with a typo refused by name instead of defaulted, the write that was not synced and the sync that makes it a fact, a replay that refuses the half-written tail a crash leaves rather than guessing what it meant, a lease whose deadline is derived from its own line (`claimed_at + ticks`) with a steal refused by naming both owners, the beat that renames a deadline and the grace that separates *expired* from *dead*, a crash that replays only what the disk would keep and writes the `expire`…
  <sub>✅ **ready** — graded course</sub>
- **[sandbox-capabilities-from-scratch/](sandbox-capabilities-from-scratch/)** - An agent's power as the intersection of what its tools declare, what its principal granted and what the world will still afford, on a world made of data (standard library only, no filesystem, no sockets, no floats): a capability per tool that is declared, granted and then intersected rather than inferred, a demand that must be a set and a vocabulary that refuses a name it does not have, a path jail that resolves `..` before anything is judged and refuses the sibling root a `startswith` test would hand over, a network policy where the port is part of the host's identity and no wildcard a reader cannot evaluate is a policy, cpu/memory/ticks limits charged all or nothing before the…
  <sub>✅ **ready** — graded course</sub>
- **[agent-metrics-from-scratch/](agent-metrics-from-scratch/)** - A trace is not a metric, measured over a fleet that writes down what happened (standard library only, no floats, no clock but the injected tick): the twelve-field event whose kind decides which of them mean anything, a half-open window that makes a tumbling set a partition and refuses an inclusive end, queue depth as a gauge derived from a state machine over the five kinds and never summed, a percentile as a nearest-rank index over exact integers, latency split into the wait, the service and the retry gap with the identity asserted, tokens and micros summed before they are divided and priced by the pool that ran the task, failure and retry rates that name their own denominators, windows whose…
  <sub>✅ **ready** — graded course</sub>
- **[interconnects-from-scratch/](interconnects-from-scratch/)** - NCCL's model in code, on a provided fabric (links with bandwidth and latency, four topologies, an executor): the cost model you write yourself (`latency + ceil(bytes / bandwidth)` per hop, a step is its slowest transfer, a plan the sum of its steps), ring and tree broadcast and reduce, the ring all-reduce with its `2(N-1)` steps and its chunks, recursive doubling with the one-hop partners it actually needs, all-gather and reduce-scatter as first-class collectives, the all-to-all whose offsets depend on the data, send/recv with full-duplex group semantics, the lower bound that decides an algorithm (SHARP modelled as a plan the executor can run), and one training step's four parallelism axes ov…
  <sub>✅ **ready** — graded course</sub>
- **[autograd-from-scratch/](autograd-from-scratch/)** - Your own engine that finds all slopes of a network in one walk, in 32 one-function stages: first with single numbers until a small network learns a circle, then with NumPy arrays until a GPT with 17,000 weights sorts digits that it never saw. With checkpoints that save memory, and a check by trying that finds wrong slopes. Needs NumPy from stage 14 (`python3 check.py`, `python3 run.py`)
  <sub>✅ **ready** — graded course</sub>
- **[distributed-training-from-scratch/](distributed-training-from-scratch/)** - One small GPT trained on many machines, in 71 one-function stages: all-reduce in trees and rings, then copies (DDP with buckets), shards (ZeRO 1 to 3, FSDP), wide layers (tensor parallel), a line (1F1B pipeline), a grid of both, experts, ring attention and bf16 with master weights. One machine is the truth, and every way must give its numbers. Checkpoints fit any number of machines, so a run survives when some of them die. The cluster is simulated with exact time, the same functions run in real processes, and the results are compared with PyTorch. Python and NumPy
- **[two-gpus-from-scratch/](two-gpus-from-scratch/)** - Two real GPUs that are not the same (16 GB and 8 GB, PCIe, no NVLink). Part A, measure: a timer that waits for the GPU, latency and bandwidth by ping-pong and least squares, the all-reduce against its model with nccl-tests' busbw, the copy through host memory in chunks, and work shared by speed and by memory (10 graded stages via `python3 check.py`, on a pretend GPU; `python3 bench.py` runs them with NCCL on the cards). Training and inference on the two cards come next
  <sub>✅ **ready** — graded course</sub>
- **[clocks-from-scratch/](clocks-from-scratch/)** - Wall clocks lie under skew; Lamport and vector clocks restore a checkable order (happens-before vs total-order caveat) on a provided integer-tick fabric (10 graded checks via `python3 check.py`)
- **[dynamo-paper/](dynamo-paper/)** - Amazon's Dynamo paper (SOSP 2007) implemented directly: consistent hashing with preference lists, vector clocks, N/R/W quorums, sloppy quorum with hinted handoff, Merkle-tree anti-entropy, and gossip membership (17 graded checks via `python3 check.py`)
  <sub>✅ **ready** — graded course</sub>
- **[aws-from-scratch/](aws-from-scratch/)** - Learn AWS by implementing toy versions of its core services: IAM policy evaluation, S3 with versioning and delete markers, SQS visibility timeouts, DynamoDB hot partitions, Lambda concurrency and cold starts, SNS filter policies and EventBridge patterns, KMS envelope encryption, VPC stateful-vs-stateless networking, plus a capstone pipeline wiring them together - and a map of which remaining AWS services are variations of which mechanism (36 graded checks, one behavior each, via `python3 check.py`)
  <sub>✅ **ready** — graded course</sub>
- **[memcached-from-scratch/](memcached-from-scratch/)** - The ops-at-scale internals of the largest cache fleet ever run, on an injected integer clock (standard library only, no threads, no wall clock, no `random`, no `hash()`): a consistent-hash ring with 150 virtual nodes that a 12,000-key sweep proves balanced and a mod-N mapping could not, slab classes that round to the smallest fit and refuse to split a value, a per-page LRU that buries a hot key with its page's stale neighbours in one counted event, the ASCII protocol byte-exact with the data chunk verified before the store and CAS tokens that distinguish EXISTS from NOT_FOUND, get-with-backup that cuts the mean while the origin's ledger rises by exactly the backups sent, statistical herding whose ramp-priced per-cache coin thins a 1,000-deep death column to 150 on an unchanged total, single-flight folded against it to show the mutex fixes depth and never width, replication to the ring's successors that makes a node crash a zero-query event and a restart re-warm through refilled reads, a stats report where every rate is derived and the counters must add up, and a capstone whose two runs of 744 request rows come out one identical byte string graded by their sha256 (10 graded stages via `python3 codecraft/cli.py run memcached-from-scratch`)
  <sub>✅ **ready** — graded course</sub>

### Operations & Reliability
- **[profiling-pytorch/](profiling-pytorch/)** - Profiling PyTorch workloads (docs/notes only)
  <sub>📖 **docs-only** — nothing to grade · feed for I1/I6 when authored</sub>
- **[kubernetes-from-scratch/](kubernetes-from-scratch/)** - The Kubernetes control plane in 45 one-function stages on a provided cluster with an integer clock: quantities (Mi against M), label selectors, the scheduler's filter and score, probe thresholds and CrashLoopBackOff, Service endpoints, the ReplicaSet reconcile loop with owner references, rolling updates inside maxSurge and maxUnavailable, rollback and history, the autoscaler formula with tolerance and stabilization, disruption budgets and drain, and one level-triggered pass that survives a dead node and a bad image (45 graded stages via `python3 check.py`)
  <sub>✅ **ready** — graded course · A11</sub>
- **[cicd-from-scratch/](cicd-from-scratch/)** - The path from a commit to production in 32 one-function stages: the pipeline as a graph (stuck jobs, waves, the critical path, a limited pool of runners), content-addressed build caching, a registry where tags move and digests do not, promotion of the digest that staging verified, versions from conventional commits, feature flags on a stable hash, canary analysis against a baseline with automatic rollback, blue-green cutover, error-budget burn alerts, and migrations the running version survives (32 graded stages via `python3 check.py`)
  <sub>✅ **ready** — graded course · A12</sub>
- **[docker-from-scratch/](docker-from-scratch/)** - A container taken apart, in 31 one-function stages over a provided host and registry: whiteouts and layers, chain IDs, the overlay mount with copy on write, the build cache and why Dockerfile order matters, a pull that verifies every blob, PID namespaces and PID 1, the mount table, port publishing, uid maps, CPU throttling, memory charging and the OOM killer, capabilities, health checks, restart policies and one create_container() that ties them together (31 graded stages via `python3 check.py`)
- **[terraform-from-scratch/](terraform-from-scratch/)** - Infrastructure as code from the inside, in 29 one-function stages against a provided cloud: references and the dependency graph, variables, known-after-apply, update against replace and how a replacement ripples downstream, deletes in reverse, prevent_destroy, create_before_destroy, an apply that records every step and stops at the first failure, the state lock and serial, drift and refresh, import and move, and one run() that ties them together (29 graded stages via `python3 check.py`)
  <sub>✅ **ready** — graded course · A13</sub>
- **[deploy-and-debug/](deploy-and-debug/)** - Running the systems in this repo and debugging them when they break: capacity math (KV cache sizing, N/R/W failure tolerance), percentiles/queueing/error budgets, root-cause diagnosis of 11 injected faults from metrics alone, and safe rollout (liveness vs readiness, canary analysis, budget-based auto-rollback) - plus a runbook of the real vllm/nodetool/nvidia-smi/k8s commands (41 one-behaviour stages via `python3 check.py`)
  <sub>✅ **ready** — graded course</sub>
- **[data-curation-from-scratch/](data-curation-from-scratch/)** - The dataset before the trainer, in 29 one-function stages: normalization and exact dedup, shingles and exact Jaccard, MinHash with a stable hash, LSH bands and the S-curve, union-find clusters, 8-gram benchmark contamination, Gopher-style quality rules, a token mixture that sums exactly to its budget, and a verifier that parses arithmetic instead of calling eval() to filter synthetic reasoning traces.
- **[video-world-model-from-scratch/](video-world-model-from-scratch/)** - How a playable video model is built, in 44 one-function stages on a provided 4x4 game: VAE reparameterization and latent scaling, flow matching with a shifted schedule and Euler sampling, patch tokens with (t, row, col) positions, 3D RoPE, a DiT block with adaLN-Zero, spatial/temporal/block-causal masks with a leak audit, diffusion forcing and scheduled sampling with measured drift, action and anchor conditioning, VQ with straight-through gradients, and latent actions recovered from unlabeled frames.
- **[fde-from-scratch/](fde-from-scratch/)** - An enterprise AI deployment whose every claim is a record a check can read back, over a provided customer that is data (`estate.py`, `network.py`, `meter.py`; standard library only, no clock, no randomness, no floats): the assertion, the session and the row, a deployment that cannot reach out, dirty invoices reconciled into a hybrid store, retrieval that filters before the limit, the legacy system as tools with the credential staying in the vault, PII masked out and restored back so nothing leaked, a workflow that stops at a person and journals the decision, the model that fits the GPU somebody else owns, the AI's work counted in hours and cents, the customer's own tickets run in shadow and answered with one ver…
  <sub>✅ **ready** — graded course</sub>

### Data Engineering & Analytics
- **[sas-lineage-tool/](sas-lineage-tool/)** - SAS field lineage parser for tracking data transformations and dependencies
  <sub>🔄 **needs checker** — templates + solutions (~1.4k lines) · slot H4 long tail</sub>
- **[web-scraping/](web-scraping/)** - Industrial web scraping/crawler library (Python/C, CUDA acceleration, CAPTCHA bypass, distributed architecture)
  <sub>🔄 **needs checker** — templates + solutions (~2.0k lines) · slot H4 long tail</sub>

### Quantitative Finance & Trading
- **[quantitative-trading/](quantitative-trading/)** - Algorithmic trading systems (statistical arbitrage, ML strategies, RL agents, market microstructure)
  <sub>🔄 **needs checker** — code exists (~5.9k lines) · slot H4 long tail</sub>

### Research Code & Graphs
- **[spectral-graphs/](spectral-graphs/)** - Spectral graph theory implementations
  <sub>🔄 **needs checker** — code exists (~0.9k lines) · slot H4 long tail</sub>
- **[world-models/](world-models/)** - World Models and Dreamer papers 1–5 (VAE + RNN controller, Dreamer v1/v2/v3, IRIS) in PyTorch
  <sub>🔄 **needs checker** — real research code (~12.9k lines) · slot H3</sub>

## Philosophy

This repository is dedicated to learning by building things from scratch. Each directory contains:
- **Template files** with TODO comments and implementation guidelines
- **Step-by-step instructions** for gradual implementation
- **Complete solutions** in the `solutions/` folder for reference
- A clear learning path from basics to advanced topics

## Structure

Each project directory contains:

```
project-name/
├── README.md              # Project overview and learning path
├── template-files         # Empty templates with TODOs and guidelines
├── Makefile              # Build configuration (for C projects)
└── solutions/            # Complete working implementations
    ├── README.md         # Solution documentation
    └── solution-files    # Fully implemented code
```

## Getting Started

1. **Choose a project** that interests you
2. **Read the README** in that directory to understand the goals
3. **Start with the template files** - they have TODOs and guidelines
4. **Implement gradually** - follow the TODO comments step by step
5. **Test frequently** - build and test as you implement each section
6. **Check solutions** when stuck or to verify your approach
7. **Learn and iterate** - understand each step before moving forward

## Implementation Approach

The templates are designed to be:
- ✅ **Gradual**: Start simple, add complexity incrementally
- ✅ **Guided**: Clear TODO comments explain what to implement
- ✅ **Balanced**: Not too easy (no hand-holding), not too hard (reasonable steps)
- ✅ **Educational**: Focus on understanding concepts, not just copying code

## Building Projects

Most C projects include a Makefile:

```bash
cd project-name/
make          # Build the project
make run      # Run the program
make test     # Run tests (if available)
make clean    # Clean build artifacts
```

## Video Courses & Learning Resources

To complement the hands-on projects in this repository, we've curated relevant video courses from universities and online platforms. These courses provide theoretical foundations and different perspectives on the topics covered here.

**Note**: This curated list is based on the excellent [cs-video-courses](https://github.com/Developer-Y/cs-video-courses) repository by Developer-Y, which maintains a comprehensive collection of Computer Science courses with video lectures.

### General Computer Science
- [CS 50 - Introduction to Computer Science, Harvard University](https://online-learning.harvard.edu/course/cs50-introduction-computer-science)
- [6.0001 - Introduction to Computer Science and Programming in Python - MIT OCW](https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/video_galleries/lecture-videos/)

### Systems Programming & Operating Systems
*Relevant for: bash-from-scratch, http-server, dns-server, c-compiler*
- [15-213 Introduction to Computer Systems - CMU](https://scs.hosted.panopto.com/Panopto/Pages/Sessions/List.aspx#folderID=%22b96d90ae-9871-4fae-91e2-b1627b43e25e%22&maxResults=150)
- [CS 162 Operating Systems - UC Berkeley](https://archive.org/details/ucberkeley-webcast-PL-XXv-cvA_iBDyz-ba4yDskqMDY6A1w_c?sort=titleSorter)
- [6.824 - Distributed Systems - MIT](https://pdos.csail.mit.edu/6.824/schedule.html)

### Compiler Design & Programming Languages
*Relevant for: c-compiler, quantum-computing-lang*
- [CS143 - Compilers - Stanford](https://web.stanford.edu/class/cs143/)
- [Theoretical CS and Programming Languages courses](https://github.com/Developer-Y/cs-video-courses#theoretical-cs-and-programming-languages)

### Cryptography & Security
*Relevant for: cryptographic-library*
- [Security Courses - Various Universities](https://github.com/Developer-Y/cs-video-courses#security)

### Parallel Computing & GPU Programming
*Relevant for: cuda-from-scratch*
- [Parallel Computing and GPU Programming courses](https://github.com/Developer-Y/cs-video-courses#computer-organization-and-architecture)

### Machine Learning & Deep Learning
*Relevant for: distributed-training, ml-in-production, mlops, ml-inference, diffusion-models, deepfake-creation, deepfake-detection, world-models*
- [CS229 - Machine Learning - Stanford](http://cs229.stanford.edu/)
- [6.S191 - Introduction to Deep Learning - MIT](http://introtodeeplearning.com/)
- [Deep Learning Specialization - Various Universities](https://github.com/Developer-Y/cs-video-courses#deep-learning)
- [Computer Vision Courses](https://github.com/Developer-Y/cs-video-courses#computer-vision)
- [Generative AI and LLMs](https://github.com/Developer-Y/cs-video-courses#generative-ai-and-llms)

### MLOps & Production ML
*Relevant for: sgl-lang, tensorrt-inference, vllm-engine*
- [Full Stack Deep Learning](https://fullstackdeeplearning.com/)
- [Machine Learning Systems Design](https://github.com/Developer-Y/cs-video-courses#machine-learning)

### LLM Agents & Retrieval
*Relevant for: agents-from-scratch, mcp-from-scratch, rag-from-scratch, vector-index-from-scratch, evals-from-scratch*
- [NirDiamant/agents-towards-production](https://github.com/NirDiamant/agents-towards-production) — end-to-end tutorials on evaluations, guardrails, deployment and cost control: what a benchmark never teaches, and the same problems flock's gate, budgets and badges solve
- [NirDiamant/RAG_Techniques](https://github.com/NirDiamant/RAG_Techniques) — every advanced RAG technique in a runnable notebook (hybrid search, reranking, graph RAG…); the catalog of variants once you have built the parts yourself with rag-from-scratch
- [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) — the master catalog of MCP servers for wiring agents to real systems (databases, APIs, tools); the index of what an mcp-from-scratch server can actually talk to

### Agent Harness Patterns
*Relevant for: agent-harness-from-scratch, agents-from-scratch, mcp-from-scratch, evals-from-scratch*
The model is one part of a coding agent; the harness decides memory, context, tools, permissions and what happens around every call. Twelve named patterns, distilled from Claude Code: persistent instruction file, scoped context assembly, tiered memory, dream consolidation, progressive compaction · explore-plan-act, context-isolated subagents, fork-join parallelism · progressive tool expansion, command risk classification, single-purpose tools · deterministic lifecycle hooks.
- [12 Agentic Harness Patterns](https://dev.to/akki907/12-agentic-harness-patterns-2jkj) — the list itself, with the trade-off of each pattern and notes from a shipped build
- [keli-wen/agentic-harness-patterns-skill](https://github.com/keli-wen/agentic-harness-patterns-skill) — the same twelve as an installable agent skill (EN/ZH), Codex CLI and Gemini CLI on the roadmap
- [huangjia2019/agent-design-patterns](https://github.com/huangjia2019/agent-design-patterns) — 28 patterns on a 7×6 coordinate grid with runnable slices taken from Claude Code, Aider, OpenHands and DeerFlow
- [mahonzhan/awesome-agent-harness](https://github.com/mahonzhan/awesome-agent-harness) — curated catalog of harnesses, agent and workflow frameworks, and emerging protocols
- [Dive into Claude Code](https://arxiv.org/abs/2604.14228) — the design-space study behind the list; and [Harness Engineering](https://arxiv.org/abs/2609.00006), a source-code anatomy of eleven production coding harnesses

### Functional Programming
*Relevant for: haskell-projects*
- [FP 101x - Introduction to Functional Programming - TU Delft](https://ocw.tudelft.nl/courses/introduction-to-functional-programming/)
- [Functional Programming courses](https://github.com/Developer-Y/cs-video-courses#theoretical-cs-and-programming-languages)

### Formal Verification
*Relevant for: lean-proofs*
- [Formal Methods and Verification courses](https://github.com/Developer-Y/cs-video-courses#theoretical-cs-and-programming-languages)

### Quantum Computing
*Relevant for: quantum-computing-lang*
- [Quantum Computing Courses](https://github.com/Developer-Y/cs-video-courses#quantum-computing)

### Computational Finance
*Relevant for: quantitative-trading*
- [Computational Finance Courses](https://github.com/Developer-Y/cs-video-courses#computational-finance)

### System Design & Distributed Systems
*Relevant for: system-design*
- [CS 75 - Building Dynamic Websites - Harvard](https://cs75.tv/2012/summer/)
- [6.824 - Distributed Systems - MIT](https://pdos.csail.mit.edu/6.824/schedule.html)
- [CMU 15-445 Database Systems](https://15445.courses.cs.cmu.edu/fall2022/)
- [Database Systems Courses](https://github.com/Developer-Y/cs-video-courses#database-systems)
- [Distributed Systems Courses](https://github.com/Developer-Y/cs-video-courses#distributed-systems)

### Data Engineering
*Relevant for: sas-lineage-tool, web-scraping*
- [Database Systems Courses](https://github.com/Developer-Y/cs-video-courses#database-systems)

### Computer Networks
*Relevant for: http-server, dns-server, communication-protocols*
- [Computer Networks Courses](https://github.com/Developer-Y/cs-video-courses#computer-networks)

**For a complete list of courses across all CS topics**, visit the [Developer-Y/cs-video-courses](https://github.com/Developer-Y/cs-video-courses) repository.

## Note

These implementations are for educational purposes. They prioritize clarity and understanding over production-ready features or performance. Use the solutions as reference, but try to implement yourself first for maximum learning!