# TODO — interesting gaps

What is **not built yet** (or only scaffolded) that would earn a graded
`*-from-scratch` module. Already-shipped courses are listed only as
prerequisites / "stop here" boundaries.

**How to build these:** use the project skill
[`.claude/skills/forja-course/`](.claude/skills/forja-course/) (aws-from-scratch
style + multi-session agent plan). Mechanical templates/mutations:
[`.claude/skills/graded-module/`](.claude/skills/graded-module/). Resource map:
[`forja-course/resources.md`](.claude/skills/forja-course/resources.md).

Sources crossed against the tree:

- the agent / RAG / context-engineering list below
- [Modular LLM Inference Handbook](https://handbook.modular.com/)
- [labmlai annotated paper implementations](https://github.com/labmlai/annotated_deep_learning_paper_implementations) / [nn.labml.ai](https://nn.labml.ai/)
- open roadmap slots in `README.md` / `codecraft/ROADMAP.md`
- [HF continuous batching](https://huggingface.co/blog/continuous_batching)
- [Stanford CS336 Spring 2025](https://cs336.stanford.edu/spring2025/)
- [JAX Scaling Book — Inference](https://jax-ml.github.io/scaling-book/inference/)
- [MIT 6.5940 EfficientML](https://hanlab.mit.edu/courses/2024-fall-65940)
- [vLLM anatomy (2025)](https://vllm.ai/blog/2025-09-05-anatomy-of-vllm)
- [mini-sglang](https://github.com/sgl-project/mini-sglang)
- [gpu-mode lectures](https://github.com/gpu-mode/lectures)
- [Triton tutorials](https://triton-lang.org/main/getting-started/tutorials/index.html)
- [AIPerf](https://github.com/ai-dynamo/aiperf)
- Modular page-level map (batching, PagedAttention, speculative, kernels, quant, observability, …) in [`resources.md`](.claude/skills/forja-course/resources.md)
- [aphyr/distsys-class](https://github.com/aphyr/distsys-class) (local [`tutorials-reference/distsys-class/`](tutorials-reference/distsys-class/); path map [`DISTSYS.md`](DISTSYS.md))
- [Xavier Bresson — GML Lecture 9: Graph Transformer](https://storage.googleapis.com/xavierbresson/lectures/GML/lecture09_graph_transformer.pdf) (NUS Graph Machine Learning)
- [DYLAN — Dynamic Graph Indexing for Label-Filtered ANNS](https://arxiv.org/pdf/2611.12539) (arXiv:2611.12539, SIGMOD 2026)

Legend: **roadmap** = already named with a slot; **new** = not on the board yet;
**scaffold** = directory or README exists, no graded checker / empty solutions.

---

## Already covered (do not re-author)

| Topic | Module |
|---|---|
| KV cache, prefix / radix / paged cache, semantic response cache | `context-caching` |
| Prompt compaction (turn-unit) | `agent-harness-from-scratch` |
| Tool loop, budgets, approval gate | `agents-from-scratch` |
| MCP (JSON-RPC, tools, resources, lifecycle) | `mcp-from-scratch` |
| Graph orchestration, handoffs, HITL-shaped approval, rework | `orchestration-from-scratch` |
| Checkpoint / journal / resume | `durable-execution-from-scratch` |
| Chunk offsets, BM25, RRF, simple rerank, citations, tenants | `rag-from-scratch` |
| Query rewrite, critique, abstain, agentic loop budget | `agentic-retrieval-from-scratch` |
| HNSW, IVF, int8 scalar quant, recall frontier | `vector-index-from-scratch` |
| Golden-ish evals, LLM-as-judge order bias, gates | `evals-from-scratch` + `eval-framework-from-scratch` |
| Metrics fold over traces (not OTel) | `agent-metrics-from-scratch` |
| OWASP-ish LLM threats, guardrails, sandbox | `llm-security-from-scratch`, `sandbox-capabilities-from-scratch` |
| Attention, RoPE, sampling, BPE | `llm-from-scratch` |
| TTFT / ITL cost model | `transformer-inference-physics` (≈ I2) |
| ZeRO / TP / PP / expert parallel *plans* | `distributed-training-from-scratch` |
| TCP / IP / ARP / retransmission on a lossy wire | `tcp-ip-from-scratch` |
| Concurrent servers (blocking → threads → reactor → futures) | `concurrent-servers-from-scratch` |
| Queue + workers (leases, backoff, dead letters) | `queue-and-workers-from-scratch` |
| Dynamo: consistent hashing, VCs, N/R/W, hinted handoff, Merkle, gossip membership | `dynamo-paper` |
| Raft + linearizability judge | `consensus-from-scratch` (H6) |
| Regional failover, RTO/RPO drill | `failover-from-scratch` (H8) |
| MQTT broker as protocol state machines | `mqtt-broker-from-scratch` |
| Lamport / vector clocks, happens-before vs total order | `clocks-from-scratch` |
| Label-filtered ANNS: trie + selective graphs + key-ancestor search + threshold inserts | `dylan-from-scratch` |

---

## Context engineering

| Idea | Why interesting | Status |
|---|---|---|
| **Context rot** — measurable degradation as the window fills (needle position × length × distraction density) | Compaction exists; *rot* as a measured failure mode does not | **new** `context-rot-from-scratch` |
| **Long-context assembly** — working set vs archive tiers with recall@budget (beyond harness compaction) | Named as K3 `memory-engine-from-scratch` | **roadmap** K3 |
| **Prompt / model ops** — versioned prompts, shadow traffic, rollback gate, cost kill-switch | K2 | **roadmap** K2 |
| **Provider prompt-cache accounting** — byte-stable prefixes, cache-hit billing, breakage when one token flips | `context-caching` is local KV; provider cache economics are different | **new** |

---

## Structured outputs

| Idea | Why interesting | Status | Resources |
|---|---|---|---|
| **Constrained decoding** — JSON Schema → regex/CFG → token mask; invalid token refused before sample | `sgl-lang/` is scaffold only; handbook § Structured outputs | **scaffold** → grade as `constrained-decoding-from-scratch` (or finish `sgl-lang`) | [mini-sglang](https://github.com/sgl-project/mini-sglang), Modular structured outputs |
| **JSON Schema repair vs refuse** — partial decode, streaming validate, close-braces heuristics measured against a golden schema suite | Common production failure; pairs with evals | **new** | mini-sglang + evals golden schemas |

---

## Tool calling & agents (gaps only)

| Idea | Why interesting | Status |
|---|---|---|
| **Multi-agent handoff protocol** — typed payloads, ownership transfer, no double-execution (beyond orchestration's graph) | Handbook § Agent harnesses | thin edge of J2; deepen or **new** `handoffs-from-scratch` |
| **Termination conditions library** — max steps, goal predicate, circular tool detection, "done" token contracts | Agents stop on budget; richer stop rules are missing | **new** |
| **OpenAI / Anthropic-compatible tool API shim** — request/response shapes, SSE deltas, tool_calls coalescing | Handbook § OpenAI / Anthropic-compatible API | **new** `openai-compat-from-scratch` |

---

## Orchestration & workflows

| Idea | Why interesting | Status |
|---|---|---|
| **Workflow patterns as data** — chain / route / parallel / map-reduce / evaluator-optimizer, each with a failure and a cost ledger | Orchestration is one graph runner; the *pattern catalog* is not a course | **new** `workflow-patterns-from-scratch` |
| **LangGraph-shaped checkpointed graph** — channels, reducers, interrupt/resume at node boundaries | Durable execution has journal; graph+channel model is different | **new** (or extend J2/J3) |

---

## Document parsing & chunking

| Idea | Why interesting | Status |
|---|---|---|
| **Document parsing** — layout blocks, reading order, tables → cells, OCR error injection with citation offsets | RAG assumes clean text; production does not | **new** `document-parsing-from-scratch` |
| **Chunking strategies compared** — recursive, semantic (embedding break), structure-aware; overlap vs citation accuracy on one golden PDF corpus | `rag` has offset-correct chunks only | **new** or extend `rag-from-scratch` |
| **Table & form understanding** — merged cells, multi-page tables, key-value forms | Highest RAG failure rate in enterprise | **new** |

---

## Embeddings & indexes

| Idea | Why interesting | Status |
|---|---|---|
| **Bi-encoder from scratch** — contrastive loss on tiny corpus, dimensionality ablation, MTEB-shaped mini-suite | `rag` uses TF-IDF on purpose; neural embed gap is explicit | **new** `embeddings-from-scratch` |
| **Cross-encoder reranker** — pairwise score, calibration, "earned its place" vs BM25 (agentic-retrieval has the *slot*, not the model) | Closes the neural half of hybrid | **new** `reranker-from-scratch` |
| **Vector DB wire protocols** — pgvector SQL semantics *or* Qdrant-like REST + filters + payload indexes, on top of `vector-index` | Algorithms exist; the *store* contract does not | **new** `vector-store-from-scratch` |
| **Hybrid search with metadata filters** — BM25+vector+filter pushdown, pre vs post filter recall traps | Partial in rag/agentic; filter algebra + ANN interaction missing | **new** or extend; hard label-filtered ANNS → **DYLAN** below |
| **Label-filtered ANNS (DYLAN)** — frequency-ordered label trie + selective graph materialization + cross-region search + threshold updates | `vector-index` has HNSW without labels; pre/post/in-filter fail selective predicates | **ready** — `dylan-from-scratch` (11 checks, 10/10 mutations) — [arXiv:2611.12539](https://arxiv.org/pdf/2611.12539) |

---

## Query transformation & GraphRAG

| Idea | Why interesting | Status |
|---|---|---|
| **Query transforms** — HyDE, step-back, multi-query, decomposition; each gated by labelled lift over a baseline | Agentic-retrieval rewrites once; the classic transform catalog is absent | **new** `query-transforms-from-scratch` |
| **GraphRAG / knowledge graphs** — entity/relation extract, community summaries, graph-local retrieval vs vector-only on a fixed corpus | Explicitly absent; high leverage after rag + agentic-retrieval | **new** `graphrag-from-scratch` |

---

## Evals & observability

| Idea | Why interesting | Status |
|---|---|---|
| **RAGAS-shaped metrics** — faithfulness, answer relevance, context precision/recall as checkable formulas on a golden set | Evals are general; RAG-specific metric suite is missing | **new** `rag-evals-from-scratch` |
| **Tracing / OpenTelemetry for LLM calls** — spans for prefill/decode/tools, baggage, export to a Langfuse-like store you implement | `agent-metrics` folds events; OTLP + span model is different | **new** `llm-observability-from-scratch` |
| **Prompt regression with shadow + slice gates** | Overlaps K2; keep one module | **roadmap** K2 |

---

## Guardrails, caching, routing

| Idea | Why interesting | Status |
|---|---|---|
| **Model cascade / fallback router** — cheap→mid→frontier, confidence or verifier gate, cost kill-switch | Partial in AI-ENGINEER K2; no graded module | **roadmap** K2 / I11 |
| **Semantic cache with measured harm** — false-hit table, TTL, tenant isolation (beyond `context-caching`'s toy) | Exists lightly; harden as production failure modes | extend `context-caching` or **new** |
| **Inference routing** — cache locality, queue depth, KV pressure (handbook § Inference routing) | I11 `ai-gateway-from-scratch` | **roadmap** I11 |
| **Agent privacy gateway** — tokenize PII before the model, restore after | K5 | **roadmap** K5 |

---

## Fine-tuning

| Idea | Why interesting | Status | Resources |
|---|---|---|---|
| **LoRA + DPO** over `autograd-from-scratch`; fine-tune vs RAG vs prompt decision defended by a number | K4 | **roadmap** K4 (dir missing) | Modular fine-tuning; labml LoRA |
| **QLoRA** — 4-bit weight storage + LoRA adapters, memory ledger vs full FT | Handbook § quantization / fine-tuning | **new** (after K4) | [MIT 6.5940](https://hanlab.mit.edu/courses/2024-fall-65940), Modular quantization |
| **Distillation** — teacher logits → student, temperature, what is lost on a tiny task | Handbook § LLM distillation; labml distillation | **new** `distillation-from-scratch` | MIT 6.5940; Modular distillation |

---

## Inference serving (Modular handbook + systems courses)

Shipped nearby: `transformer-inference-physics`, `context-caching`, `vllm-engine` (**scaffold**, no checker), `distributed-training-from-scratch`, `ml-inference` (needs port/checker).

Syllabus backdrop: [CS336](https://cs336.stanford.edu/spring2025/), [JAX Scaling Book — Inference](https://jax-ml.github.io/scaling-book/inference/), [Modular handbook](https://handbook.modular.com/).

| Idea | Primary resources | Status |
|---|---|---|
| Continuous batching + chunked prefill + starvation | [HF continuous batching](https://huggingface.co/blog/continuous_batching), Modular batching + chunked prefill, Scaling Book inference | **ready** — `serving-scheduler-from-scratch` (10 checks, 10/10 mutations) |
| Speculative decoding (draft/target acceptance math) | Modular speculative decoding | **roadmap** I8 |
| Prefill–decode disaggregation | Modular PD disagg; vLLM anatomy | **new** (or fold into I3/I7) |
| KV cache offloading (CPU/NVMe) | Modular KV offloading | **new** |
| PagedAttention graded end-to-end | [vLLM anatomy](https://vllm.ai/blog/2025-09-05-anatomy-of-vllm), Modular PagedAttention | **scaffold** finish/grade `vllm-engine` or port as H2 |
| Quantization formats (INT8/FP8/INT4) + VRAM calculator as checks | Modular quantization; MIT 6.5940 | **roadmap** I5 (port first) |
| FlashAttention / tiling / online softmax | [Triton tutorials](https://triton-lang.org/main/getting-started/tutorials/index.html), [gpu-mode lectures](https://github.com/gpu-mode/lectures), Modular FlashAttention | **roadmap** I6 `kernels-from-scratch` |
| Distributed inference (shard + measure comms) | Scaling Book; Modular distributed inference | **roadmap** I7 |
| Inference cost / goodput / SLO percentiles | Modular metrics/cost; [AIPerf](https://github.com/ai-dynamo/aiperf) for I12 harness ideas | **roadmap** I11, I12 |
| Weight delivery / cold start | Modular autoscaling & cold starts | **roadmap** I14 |
| Serving cluster bring-up / drain / rolling upgrade | Modular InferenceOps | **roadmap** I13 |
| Offline batch inference scheduler | Modular offline batch | **new** |
| Multi-model pipelines (router → specialist → verifier) | Modular multi-model pipelines | **new** / K2 |
| GPU scheduling (MIG, preemption cost) | Modular choosing GPU; gpu-mode | **roadmap** I10 |

---

## Distributed systems (aphyr / Jepsen syllabus)

Practitioner path (not NCCL — that is `DISTRIBUTED.md` / I9). Full map:
[`DISTSYS.md`](DISTSYS.md). Outline (local):
[`tutorials-reference/distsys-class/`](tutorials-reference/distsys-class/)
([upstream](https://github.com/aphyr/distsys-class)). Lab *shapes*:
[Maelstrom](https://github.com/jepsen-io/maelstrom) — reimplement as provided
worlds; do not wrap Maelstrom.

Spine already shipped (do the outline beside these, do not re-author):
`tcp-ip-from-scratch` → `concurrent-servers-from-scratch` → `dynamo-paper` →
`consensus-from-scratch` → `failover-from-scratch` (+ `queue-and-workers-from-scratch`,
`mqtt-broker-from-scratch`).

| Idea | Why interesting | Status | Resources |
|---|---|---|---|
| **Logical clocks** — Lamport clocks, vector clocks, causality diagrams as the lesson (not buried inside Dynamo) | Outline treats Clocks as its own day; Dynamo only consumes VCs | **ready** — `clocks-from-scratch` (10 checks, 8/8 mutations) | distsys-class § Clocks; Maelstrom echo (causality warm-up) |
| **Consistency models as history checks** — monotonic reads/writes, RYW, writes-follow-reads, causal, sequential, linearizable on fixed histories | Outline’s Consistency ladder; H6 already judges linearizability for Raft only | **new** `consistency-models-from-scratch` | distsys-class § Consistency; cite H6 for linearizability stop-here |
| **Availability vocabulary** — total / sticky / high / majority available as checkable predicates over a partition schedule | Outline § Availability; pairs with consistency tradeoffs | fold into `consistency-models-from-scratch` or thin companion | distsys-class § Availability, § Tradeoffs |
| **Gossip broadcast** — epidemic fanout, topology-aware peers, anti-entropy, partition heal measured (ops delivered vs duplicate/loss) | Dynamo has membership gossip, not the broadcast lab | **new** `gossip-broadcast-from-scratch` | Maelstrom [Broadcast](https://github.com/jepsen-io/maelstrom/blob/main/doc/03-broadcast/index.md); distsys-class § Gossip |
| **CRDTs** — G-Set → PN-Counter → one observed-remove set; convergence under reorder/dup/drop; no coordination | No forja module; Maelstrom’s CRDT labs are the shape | **new** `crdt-from-scratch` | Maelstrom [G-Set](https://github.com/jepsen-io/maelstrom/blob/main/doc/04-crdts/01-g-set.md) / [counters](https://github.com/jepsen-io/maelstrom/blob/main/doc/04-crdts/02-counters.md); distsys-class § CRDTs |
| **CALM / avoid-consensus patterns** — when monotonic + coordination-free is enough; foil that incorrectly reaches for Raft | Outline § Avoid Consensus; keeps H6 from becoming the default hammer | **new** thin module or README+checks bolted onto `crdt-from-scratch` | distsys-class § CALM, § Gossip, § CRDTs, § HATs |
| **Single-writer transactor** — Datomic-shaped append log, shared state, persistent trees, optional optimization pass | Maelstrom Datomic labs; no forja analogue | **new** `transactor-from-scratch` | Maelstrom [Datomic labs](https://github.com/jepsen-io/maelstrom/blob/main/doc/05-datomic/01-single-node.md); distsys-class pattern language (immutable values / mutable identities) |

Non-goals for this list: re-authoring Raft (`consensus-from-scratch`) or the full
Dynamo stack (`dynamo-paper`); wrapping Maelstrom as the grader; NCCL / ZeRO
(that is the training track).

Suggested build order inside this track: ~~clocks~~ → **consistency-models →
gossip-broadcast → crdt (+ CALM) → transactor**, then return to H6/H8 only for
review.

---

## Paper implementations (labml) worth a forja module

Only the ones that still look useful *after* the systems courses above.
Skip the long tail of transformer variants unless you care about architecture history.

| Paper / family | Why it still earns a slot | Status |
|---|---|---|
| **Adam + friends** (Adam, warmup, maybe Sophia) | Every training story assumes it; math/optimization stops at GD/momentum | **new** `optimizers-from-scratch` |
| **Normalization suite** (LayerNorm, BatchNorm, RMSNorm) | Used everywhere; never graded | **new** `normalization-from-scratch` |
| **DDPM / DDIM / U-Net** | `diffusion-models/` is TODO stubs + empty solutions | **scaffold** finish & grade |
| **PPO + GAE** (and/or DQN) | World-models ≠ classic policy gradient; RL gap | **new** `ppo-from-scratch` |
| **ResNet** | Residual + BN as the canonical CNN lesson | **new** (low priority) |
| **StyleGAN2 or WGAN-GP** | Only if generative vision is a goal; deepfake dirs are not this | optional |
| **ViT** | Nice bridge after attention + patch embed | optional |
| **Graph Transformer + GraphViT** (Dwivedi–Bresson; He–Bresson–LeCun) | Over-squashing foil to MP-GNNs; LapPE; sparse/dense attn; patch hierarchy — see section below | **new** `graph-transformer-from-scratch` |
| GAT / Capsule / CFR / FTA / PonderNet / … | Low leverage vs systems backlog (GAT alone ≠ Graph Transformer) | skip unless curiosity |

---

## Suggested build order (interesting ∩ unfinished)

Each item is a multi-session agent job via `forja-course` (design → solutions →
checks → templates → mutations). Prefer Qwen (or similar) for solution/check
loops; keep session 0 design with a stronger model if available.

1. **I3** serving scheduler — HF continuous batching + Scaling Book + Modular
2. **Constrained decoding** / rebuild `sgl-lang` from [mini-sglang](https://github.com/sgl-project/mini-sglang)
3. **vLLM anatomy rebuild** — grade or replace `vllm-engine` scaffold
4. **K4** fine-tuning (LoRA/DPO) — already justified by AI-ENGINEER
5. **Query transforms** + **GraphRAG** (closes retrieval catalog)
6. **Embeddings** + **cross-encoder reranker** (neural half of RAG)
7. **Document parsing** (makes RAG honest on real files)
8. **Context rot** + **K3** memory engine
9. **I8** speculative decoding · **I6** kernels (Triton + gpu-mode) · finish **diffusion**
10. **llm-observability** (OTel/Langfuse-shaped)
11. **rag-evals** (Ragas-shaped) · **vector-store** (pgvector/Qdrant contract)
12. **I12** inference benchmark ideas from [AIPerf](https://github.com/ai-dynamo/aiperf)
13. **Optimizers** + **normalization** (labml core that training still needs)
14. **I5/I7/I11–I14** as capacity allows; mine [CS336](https://cs336.stanford.edu/spring2025/) for mechanism boundaries
15. **`looped-transformer-from-scratch`** (core RLT/LPT/Hyperloop/OperLoop/LoopCD) — after `llm-from-scratch`
16. **`memorilla-from-scratch`** — after rag + vector-index (+ embeddings); contrasts with roadmap K3
17. LiFT / Looped-DiT / LAST / LoopQuant / RecursiveMAS — only after core loop + diffusion/quant/agents prereqs
18. **Distributed systems gaps** ([`DISTSYS.md`](DISTSYS.md)): ~~`clocks-from-scratch`~~ → `consistency-models-from-scratch` → `gossip-broadcast-from-scratch` → `crdt-from-scratch` → `transactor-from-scratch`
19. **`graph-transformer-from-scratch`** — after `llm-from-scratch` + `spectral-graphs` (LapPE / Fiedler already exist; do not re-author)
20. ~~**`dylan-from-scratch`**~~ — **ready** (11 checks); after `vector-index-from-scratch`

---

## DYLAN — `dylan-from-scratch` (**ready**)

Paper: [Dynamic Graph Indexing for Label-Filtered Approximate Nearest Neighbor Search](https://arxiv.org/pdf/2611.12539)
(arXiv:2611.12539 · Jiang, Yang, Zhang, Yang, Wang · SIGMOD 2026 / PACMMOD).
Index name: **DYLAN** (DYnamic Label-filtered Approximate Nearest neighbor search).

**Shipped** as [`dylan-from-scratch/`](dylan-from-scratch/) (11 checks, 10/10 mutations).
Nearby but different (do not re-author):

| Existing / roadmap | Why it is not DYLAN |
|---|---|
| `vector-index-from-scratch` | Exact / IVF / HNSW / quant / recall frontier — **no** label predicates, trie, or multi-graph cover |
| Hybrid metadata filters (row above) | BM25+vector+pushdown *shape*; DYLAN is the graph-ANNS answer when filters fragment HNSW |
| `vector-store-from-scratch` (**new**) | Wire/SQL contract over an index; DYLAN is the *index mechanism* |
| GraphRAG (**new**) | Entity/community retrieval over a knowledge graph; not label-set ANNS |
| ACORN / Filtered-DiskANN / UNG / UniFilter / Curator (paper Table 1) | Cite as foils in README; do not ship five courses |

Shipped ladder (one paper mechanism per file): `predicates` → `exact` → `foils` →
`label_trie` → `materialize` → `cover` → `search` → `maintenance` → `capstone`.
HNSW *layers* stay in `vector-index-from-scratch`; optional follow-ups: lazy-delete
compaction, `supplementEdges`, BM25 hybrid foil course, `vector-store` wire on top.

---

## Graph Transformer — `graph-transformer-from-scratch` (**new**)

Lecture source: [Xavier Bresson — GML Lecture 9: Graph Transformer](https://storage.googleapis.com/xavierbresson/lectures/GML/lecture09_graph_transformer.pdf)
(NUS Graph Machine Learning, Oct 2026). Core papers the slides generalize:
Dwivedi–Bresson *A generalization of transformer networks to graphs* (AAAI 2021);
He–Bresson–LeCun *A Generalization of ViT/MLP-Mixer to Graphs* (GraphViT, 2022);
SAN / GPS++ as hybrid citations, not separate courses.

**Not built.** Nearby but different:

| Existing / roadmap | Why it is not Graph Transformer |
|---|---|
| `spectral-graphs` | Laplacian, Fiedler, spectral clustering / PageRank — PE *ingredients*, not attention on graphs |
| `llm-from-scratch` | Sequence attention + RoPE; no graph sparsity, edge features, or LapPE |
| GraphRAG (`graphrag-from-scratch`, **new**) | Retrieval over a knowledge graph; not a GNN/Transformer architecture course |
| labml GAT (TODO “skip unless curiosity”) | Softmax neighbor attention inside MP-GNN; missing LapPE, dense/sparse GT block, GraphViT patches |
| ViT (optional paper row) | Regular-grid patches; GraphViT’s hard part is irregular partition + GNN patch embed |

Thesis for the course (forja style): message-passing GNNs hit over-squashing on long-range
tasks; a Graph Transformer restores one-hop global (or sparse-neighborhood) attention with
Laplacian positional encodings and optional edge features; GraphViT then patches the graph
so global attention costs O(p²) with p ≪ n. Graders check *contracts and failure modes* on
tiny fixed graphs (ints / basis-points / shape ledgers) — no OGB training run inside `check.py`.

### TODOs (do not implement yet — design → solutions → checks → templates → mutations via `forja-course`)

**Session 0 — design**

- [ ] Mechanism table from the lecture outline: arch review foil → PE → over-squashing → GT block → GraphViT hierarchy
- [ ] Named DESIGN DECISIONs: sparse vs dense attention mask; LapPE (and sign/basis ambiguity); edge features in scores; patch partition as *provided* vs learner-written
- [ ] Limit cases: MP-GNN fails long-range / bottleneck graph; dense GT mitigates but O(n²); GraphViT recovers linear-ish cost with p patches
- [ ] World fixtures: tiny graphs with known bottlenecks, fixed LapPE (or provided EVD), sparse adjacency masks, toy edge attrs; optional METIS/HEM *provided* partitions (not an exercise)
- [ ] Explicit non-goals: no full GPS++ / OGB-LSC; no GPU sparse kernels; no re-authoring `spectral-graphs` EVD theory; SAN/GPS as README “rest of X”

**Stages (draft — collapse/split in session 0)**

- [ ] **S1 MP foil** — isotropic / anisotropic one-hop update; receptive field grows only with depth (ledger: hops vs layers)
- [ ] **S2 Over-squashing** — bottleneck graph fixture: info from a distant leaf must compress through a cut; MP check fails a long-range predicate
- [ ] **S3 LapPE** — inject k Laplacian eigenvectors as node PE; permutation equivariance of features under node relabel; document sign-flip / multiplicity ambiguity as a mutation target
- [ ] **S4 Dense GT** — full self-attention over nodes + LapPE; one layer reaches all pairs; long-range predicate passes; cost ledger O(n²)
- [ ] **S5 Sparse GT** — attention masked to graph neighborhood (O(n+m)); recovers local bias; long-range needs depth or denser mask
- [ ] **S6 Edge features** — bilinear / gate term in attention scores from e_ij; molecular-bond-shaped fixture where ignoring edges fails
- [ ] **S7 GraphViT patches** — provided partition → GNN patch embed → Transformer on p tokens → readout; assert p ≪ n and attention cost uses p
- [ ] **S8 Hierarchy (optional)** — HEM/METIS-shaped multi-level tokens; stop if S1–S7 already fill the mechanism budget
- [ ] **S9 Expressivity foil (optional)** — two graphs MP cannot separate, GT/GraphViT can on the fixture (keep tiny; cite WL only in README)

**Prereqs / order**

- After: `llm-from-scratch` (MHA / PE vocabulary), `spectral-graphs` (Laplacian / Fiedler — cite, do not duplicate)
- Beside / after: optional ViT paper row if you want patch intuition before GraphViT
- Not a substitute for GraphRAG; not a reason to grade GAT alone
- Build order slot: item 19 above — after systems backlog pressure eases, or when teaching GML / AI-for-science path

**Resources to pin in `forja-course/resources.md` when authoring**

- [ ] https://storage.googleapis.com/xavierbresson/lectures/GML/lecture09_graph_transformer.pdf
- [ ] Dwivedi–Bresson, *A generalization of transformer networks to graphs*, AAAI 2021
- [ ] He–Bresson–LeCun, GraphViT / MLP-Mixer on graphs, 2022
- [ ] Belkin–Niyogi Laplacian Eigenmaps (PE); Kreuzer et al. SAN (spectral attention) as “rest of X”
- [ ] Existing forja: `spectral-graphs/`, `llm-from-scratch/`

---

## Looped transformers (all **new** — none shipped)

Source survey: [Turing Post — 10 Looped Transformer Papers](https://www.turingpost.com/p/10-looped-transformer-papers).
Nearby that is *not* this: `llm-from-scratch` (vanilla stack), `transformer-inference-physics`
(cost model), scaffold `diffusion-models/`, roadmap I5 quant — none reuse a shared
block across recurrent passes.

**Do not** ship ten separate courses. Prefer one graded core
`looped-transformer-from-scratch` that owns the shared mechanism table, then
optional modality / decoding / quant extensions.

| Paper | Mechanism to grade | Status | Suggested home |
|---|---|---|---|
| **Recurrent Looped Transformer (RLT)** | Causal encoder → shared input memory; recurrent decoder state per token | **new** | core course stage(s) |
| **Looped Prediction Transformer (LPT)** | Later passes reuse first-pass attention memory (shared vs local KV); hybrid + gated DeltaNet optional | **new** | core (memory-reuse stage) |
| **Recursive Multi-Agent Systems (RecursiveMAS)** | Loop over agents exchanging *hidden states* via RecursiveLink; frozen bases, train links only | **new** | after core + `orchestration` / agents — `recursive-mas-from-scratch` |
| **Loop Flow Transformers (LiFT)** | Shared DiT core looped in depth; continuous depth coord; more loops at infer than train | **new** | after finish `diffusion-models` — `lift-from-scratch` or diffusion extension |
| **Looped Diffusion Transformer (Looped-DiT)** | Reuse blocks *inside* each denoising step; flow-match intermediate loops; self-modulating attn | **new** | same diffusion family as LiFT |
| **LAST** | Full spectrogram pass once; later loops update class token only over cached K/V | **new** | optional audio track — `last-from-scratch` |
| **LoopCD** | Training-free contrastive decode: early loop = weak ref vs final (logits or hidden) | **new** | core decoding stage or `loopcd-from-scratch` |
| **Hyperloop Transformer** | Begin / looped-middle / end; hyper-connections on multi residual streams between loops | **new** | core architecture stage |
| **OperLoop** | Each loop as optimizer step: delta objective, adaptive step, state decay | **new** | core or after `optimizers-from-scratch` |
| **LoopQuant** | PTQ aware of activation drift across loops; shared scales/rotations; loop-sensitive bit width | **new** | after I5 `quantization-from-scratch` |

Bonus insight paper (not a build target unless teaching overthinking): *Learning to
Compute Is Not Learning to Retain or Reuse* — correct answer ≠ reusable state;
retention / freeze timing as a checkable failure mode in the core course.

Suggested core mechanism table (session 0 design):

1. Shared block + loop counter (depth vs params ledger)
2. KV / memory reuse across passes (LPT-shaped)
3. Begin–middle–end + optional hyper-connections (Hyperloop-shaped)
4. Loop-as-update (OperLoop delta / step / decay)
5. Early-vs-final decode (LoopCD)
6. Limit cases: answer correct but state not retainable; loop count at infer ≠ train

---

## MEMORILLA — `memorilla-from-scratch` (**new**)

Paper / site: [memory.stanford.edu](https://memory.stanford.edu/) · arXiv:2610.21375
(*Memorilla: Latent Semantic Memory for LLMs*).

**Not built.** Nearby but different:

| Existing / roadmap | Why it is not Memorilla |
|---|---|
| K3 `memory-engine-from-scratch` (**roadmap**) | Working / episodic / semantic *tiers as data structures* + recall@budget — not learned memory slots → LLM input embeddings |
| `rag-from-scratch` / `agentic-retrieval` / `vector-index` | Retrieve *text* into context; Memorilla returns a fixed budget of *memory tokens* after reading the whole store |
| `context-caching` / compaction in `agent-harness` | Cache / shrink prompt text; not a trained query-dependent compressor over a document store |
| K4 fine-tuning (**roadmap**) | Trains the LLM (or LoRA); Memorilla freezes encoder + LLM and trains only the memory module |

Thesis for the course (forja style): a frozen encoder writes one embedding per
document; learned slots read query + entire store and emit a fixed number of
memory tokens into a frozen LLM; growth cost is one encode; serving cost stays
flat as the collection grows. Graders check *contracts and failure modes*, not
a full Qwen3-8B training run — tiny dims, toy corpus, ints/basis-points where
the house rules apply; optional torch path only if the skill’s world needs it.

### TODOs (do not implement yet — design → solutions → checks → templates → mutations via `forja-course`)

**Session 0 — design**

- [ ] Mechanism table: remember (encode+store) vs recall (slots→memory tokens) vs answer (frozen LLM)
- [ ] Named DESIGN DECISIONs: fixed token budget; query-dependent slots; reusable doc embeddings; frozen LLM/encoder; what is trained
- [ ] Limit cases: RAG wins on verbatim names; Memorilla wins on weak lexical / multi-hop compose; PubMed-short “read the text” baseline beats both
- [ ] World fixtures: tiny encoder (fixed), document store, query set with multi-hop + personalization-style pairs, frozen “LLM” that only sees memory tokens + query embeddings
- [ ] Explicit non-goals: no full NarrativeQA/PersonaMem training; no YaRN; no real H100 latency claims inside the checker

**Stages (draft — collapse/split in session 0)**

- [ ] **S1 Store** — encode doc once; append-only store; re-encode refused for unchanged bytes; store size = N embeddings
- [ ] **S2 Budget** — K memory tokens always, independent of N; assert shape invariant as N grows
- [ ] **S3 Slots / recall** — learned slots attend over query + all store vectors; output K vectors in LLM embed space
- [ ] **S4 Query dependence** — same store, two queries → different memory tokens (cosine / argmax doc attribution check)
- [ ] **S5 Collection-wide access** — answer that needs two weakly related docs fails under top-1 RAG fixture, passes under full-store slots
- [ ] **S6 Train boundary** — only memory-module params update; encoder/LLM weight tensors frozen (checksum / requires_grad ledger)
- [ ] **S7 RAG side-by-side** — same embeddings; RAG returns text chunks; Memorilla returns K tokens; token-count ledger (full context vs RAG-k vs K)
- [ ] **S8 Failure modes** — exact-name / ID questions: Memorilla loses detail under tiny K; document the miss as a check, not a bug
- [ ] **S9 Serving cost model** — encode-once + recall FLOPs vs full-context tokens; flat-ish cost as N grows (ints: bytes/FLOPs ledger like inference-physics)
- [ ] **S10 Agent memory (optional)** — TextWorld-shaped toy: growing history → K tokens; untrained memory ≤ baseline; trained memory lifts success (tiny RL or supervised targets)
- [ ] **S11 Hybrid oracle bound (optional)** — questions only-RAG / only-Memorilla / either; no forced hybrid product

**Prereqs / order**

- After: `llm-from-scratch` (attention/embed), `rag-from-scratch` + `vector-index` (store contract), preferably K3 if you want tier vocabulary contrast in the README
- Before or parallel: K5 privacy does not apply; K4 is unrelated (do not fold Memorilla into fine-tuning)
- Build order slot: after embeddings/reranker + document-parsing gaps, beside or instead of a thin K3 if Memorilla is the memory thesis you want graded

**Resources to pin in `forja-course/resources.md` when authoring**

- [ ] https://memory.stanford.edu/
- [ ] arXiv:2610.21375
- [ ] FactKG / PersonaMem-style *toy* fixtures (synthetic triples + scattered prefs), not full datasets in-repo

---

## Explicit non-goals (for this list)

- Re-implementing LangChain/LangGraph as an API clone
- Binding to real OpenAI/Anthropic keys inside graders
- Porting all 60+ labml tutorials
- Vendor lock-in courses (Qdrant-only, Pinecone-only) — prefer the *contract*, mock the wire
- Wrapping Triton/vLLM as thin homework — reimplement the *mechanism* under test
- Full-scale Memorilla / looped-LM training runs inside graders (mechanisms + ledgers only)
- Ten separate looped-transformer courses — one core + optional extensions
- Wrapping Maelstrom as the forja grader — steal lab shapes, ship a stdlib provided world
- Re-authoring Raft (`consensus-from-scratch`) or full Dynamo (`dynamo-paper`) from aphyr’s outline
- Full OGB / GPS++ training inside Graph Transformer graders — mechanisms + tiny fixtures only
- Re-authoring Laplacian theory already in `spectral-graphs` — GT consumes LapPE as a provided/encoded PE
- Full DYLAN paper benchmarks (TripClick / YTB-Audio / …) inside graders — tiny fixtures + recall/work ledgers only
- Re-authoring HNSW from scratch inside DYLAN — consume `vector-index-from-scratch` contracts
