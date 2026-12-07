# Resources → modules

Cite a **specific page or lecture**, not the whole site, in DESIGN.md and
solution docstrings. Prefer primary sources over secondary summaries.

Session sources (Nov 2026 planning): every URL below was in scope for `TODO.md`
/ forja-course. Keep this file and the TODO Sources list in sync when adding more.

---

## Primary session URLs (must stay linked from TODO.md)

| Resource | Use for |
|---|---|
| [labmlai annotated DL implementations](https://github.com/labmlai/annotated_deep_learning_paper_implementations) ([nn.labml.ai](https://nn.labml.ai/)) | Optimizers, norms, diffusion, PPO, LoRA — only modules TODO.md marks worth building |
| [Modular LLM Inference Handbook](https://handbook.modular.com/) ([llms.txt](https://handbook.modular.com/llms.txt)) | Full inference glossary/ops; page-level map below |
| [HF continuous batching](https://huggingface.co/blog/continuous_batching) | I3 serving scheduler |
| [Stanford CS336 Spring 2025](https://cs336.stanford.edu/spring2025/) | Syllabus backdrop; mechanism boundaries for new courses |
| [JAX Scaling Book — Inference](https://jax-ml.github.io/scaling-book/inference/) | Roofline, batching, parallel decode; I2/I3 |
| [MIT 6.5940 EfficientML (Fall 2024)](https://hanlab.mit.edu/courses/2024-fall-65940) | Quantization, distillation, efficient inference — I5, K4, distillation |
| [vLLM anatomy (2025-09-05)](https://vllm.ai/blog/2025-09-05-anatomy-of-vllm) | Rebuild/grade `vllm-engine`; PagedAttention, scheduler |
| [mini-sglang](https://github.com/sgl-project/mini-sglang) | Rebuild `sgl-lang` / constrained decoding |
| [gpu-mode lectures](https://github.com/gpu-mode/lectures) | I6 / CUDA path |
| [Triton tutorials](https://triton-lang.org/main/getting-started/tutorials/index.html) | I6 kernels |
| [AIPerf](https://github.com/ai-dynamo/aiperf) | I12 inference benchmark harness ideas |

---

## Inference serving & schedulers

| Resource | Use for |
|---|---|
| HF continuous batching | I3 — iteration scheduling, padding waste, continuous vs static |
| vLLM anatomy | `vllm-engine` rebuild; KV allocator |
| Scaling Book — Inference | Cost model + batching math with `transformer-inference-physics` |
| Modular handbook | Prefix cache, chunked prefill, speculative, PD disagg, routing, goodput |
| AIPerf | I12 load shapes / latency percentiles |

## Structured generation

| Resource | Use for |
|---|---|
| mini-sglang | Smallest readable SGLang-shaped runtime |
| Modular [Structured outputs](https://handbook.modular.com/model-interaction/structured-outputs) | JSON Schema / constrained decoding contracts |

## Kernels, GPU, Triton

| Resource | Use for |
|---|---|
| Triton tutorials | Fused attention, softmax, matmul patterns |
| gpu-mode lectures | Warps, memory hierarchy, profiling |
| Modular FlashAttention + GPU fundamentals | Online softmax, tiling, HBM traffic for checks |
| MIT 6.5940 | Quant / prune / distill companions |

## Full-stack / papers

| Resource | Use for |
|---|---|
| CS336 Spring 2025 | End-to-end LM systems syllabus |
| labmlai + nn.labml.ai | Paper implementations when TODO says so |

## RAG / agents gaps (external only where forja is thin)

| Gap module | Extra reading |
|---|---|
| `query-transforms-from-scratch` | HyDE / step-back papers (cite arXiv in DESIGN.md) |
| `graphrag-from-scratch` | Microsoft GraphRAG + local graph traversal |
| `rag-evals-from-scratch` | Ragas metric formulas (reimplement, do not wrap) |
| `document-parsing-from-scratch` | Layout/table; OCR as injected-error model |
| `llm-observability-from-scratch` | Modular [observability](https://handbook.modular.com/infrastructure-and-operations/comprehensive-observability); OTel/Langfuse shapes |

## Distributed systems (practitioner syllabus)

| Resource | Use for |
|---|---|
| [aphyr/distsys-class](https://github.com/aphyr/distsys-class) (local: `tutorials-reference/distsys-class/`) | Vocabulary + ladder for the distributed path; cite outline § headings in DESIGN.md |
| [jepsen-io/maelstrom](https://github.com/jepsen-io/maelstrom) | Lab shapes (echo, broadcast, CRDT, Datomic-style, Raft) — reimplement as forja provided worlds, do not wrap Maelstrom |
| Curriculum map | Root `DISTSYS.md` — aphyr sections → shipped modules → gap courses |

## Style references (always)

| Path | Why |
|---|---|
| `aws-from-scratch/` | Voice, mechanism table, checker tone |
| `PHILOSOPHY.md` | Non-negotiables |
| `.claude/skills/graded-module/` | Templates, mutations |
| `llm-from-scratch/`, `dynamo-paper/` | Compact graded stdlib courses |
| `transformer-inference-physics/` | Integer cost-model pattern |

---

## Modular handbook — full page map

Markdown: append `.md` to any handbook URL. Index: https://handbook.modular.com/llms.txt

### Getting started → deployment / model choice courses

| Page | TODO / module |
|---|---|
| [Planning your deployment](https://handbook.modular.com/getting-started) | I13 / ops context |
| [Choosing the right model](https://handbook.modular.com/getting-started/choosing-the-right-model) | K2 prompt-ops |
| [Choosing the right GPU](https://handbook.modular.com/getting-started/choosing-the-right-gpu) | I10 |
| [Calculating GPU memory](https://handbook.modular.com/getting-started/calculating-gpu-memory-for-llms) | I5, I2 |
| [Choosing inference framework](https://handbook.modular.com/getting-started/choosing-the-right-inference-framework) | vllm-engine / I3 README |
| [Serverless vs self-hosted](https://handbook.modular.com/getting-started/serverless-vs-self-hosted-llm-inference) | I11 gateway |
| [On-prem LLMs](https://handbook.modular.com/getting-started/on-prem-llms) | I13 |
| [BYOC](https://handbook.modular.com/getting-started/bring-your-own-cloud) | optional ops |

### Foundations → already mostly covered by llm-from-scratch + I2

| Page | TODO / module |
|---|---|
| [What is LLM inference?](https://handbook.modular.com/llm-inference-basics/what-is-llm-inference) | background |
| [How does an LLM work?](https://handbook.modular.com/llm-inference-basics/how-does-llm-inference-work) | llm-from-scratch |
| [Training vs inference](https://handbook.modular.com/llm-inference-basics/training-inference-differences) | I2 |
| [CPU vs GPU vs TPU](https://handbook.modular.com/llm-inference-basics/cpu-vs-gpu-vs-tpu) | I2 / I10 |
| [Key metrics](https://handbook.modular.com/llm-inference-basics/llm-inference-metrics) | I2, I12 |

### Inference optimization → I3 / I7 / I8 / caches

| Page | TODO / module |
|---|---|
| [Static/dynamic/continuous batching](https://handbook.modular.com/inference-optimization/static-dynamic-continuous-batching) | **I3** |
| [PagedAttention](https://handbook.modular.com/inference-optimization/pagedattention) | **vllm-engine** |
| [Prefix caching](https://handbook.modular.com/inference-optimization/prefix-caching) | context-caching (done) |
| [KV cache offloading](https://handbook.modular.com/inference-optimization/kv-cache-offloading) | **new** KV offload |
| [Prefill-decode disaggregation](https://handbook.modular.com/inference-optimization/prefill-decode-disaggregation) | **new** / I3–I7 |
| [Speculative decoding](https://handbook.modular.com/inference-optimization/speculative-decoding) | **I8** |
| [Inference routing](https://handbook.modular.com/inference-optimization/inference-routing) | **I11** |
| [Offline batch inference](https://handbook.modular.com/inference-optimization/offline-batch-inference) | **new** |
| [Parallelisms](https://handbook.modular.com/inference-optimization/data-tensor-pipeline-expert-hybrid-parallelism) | I7 + distributed-training-from-scratch |
| [LLM performance benchmarks](https://handbook.modular.com/inference-optimization/llm-performance-benchmarks) | **I12** + AIPerf |

### Kernel optimization → I6 / G2

| Page | TODO / module |
|---|---|
| [FlashAttention](https://handbook.modular.com/kernel-optimization/flashattention) | **I6** |
| [GPU architecture](https://handbook.modular.com/kernel-optimization/gpu-architecture-fundamentals) | I6, gpu-mode |
| [Threads/warps/blocks](https://handbook.modular.com/kernel-optimization/gpu-architecture-fundamentals/threads-warps-blocks) | I6 |
| [Streaming multiprocessors](https://handbook.modular.com/kernel-optimization/gpu-architecture-fundamentals/streaming-multiprocessors) | I6 |
| [GPU memory hierarchy](https://handbook.modular.com/kernel-optimization/gpu-architecture-fundamentals/gpu-memory) | I6 |
| [Tensor Cores](https://handbook.modular.com/kernel-optimization/gpu-architecture-fundamentals/tensor-cores) | I6 |
| [Kernel optimization for LLM inference](https://handbook.modular.com/kernel-optimization/kernel-optimization-for-llm-inference) | I6 |
| [Kernel optimization tools](https://handbook.modular.com/kernel-optimization/kernel-optimization-tools) | Triton / Mojo / MAX choice — README only |

### Model preparation → K4 / I5 / distillation

| Page | TODO / module |
|---|---|
| [LLM quantization](https://handbook.modular.com/model-preparation/llm-quantization) | **I5** |
| [LLM fine-tuning](https://handbook.modular.com/model-preparation/llm-fine-tuning) | **K4** |
| [LLM distillation](https://handbook.modular.com/model-preparation/llm-distillation) | **distillation-from-scratch** |

### Model interaction → mostly built; remaining gaps

| Page | TODO / module |
|---|---|
| [Structured outputs](https://handbook.modular.com/model-interaction/structured-outputs) | constrained decoding / sgl-lang |
| [Function calling](https://handbook.modular.com/model-interaction/function-calling) | agents-from-scratch (done) |
| [MCP](https://handbook.modular.com/model-interaction/model-context-protocol) | mcp-from-scratch (done) |
| [Agent harnesses](https://handbook.modular.com/model-interaction/agent-harnesses) | agent-harness-from-scratch (done) |
| [OpenAI-compatible API](https://handbook.modular.com/model-interaction/openai-compatible-api) | **openai-compat-from-scratch** |
| [Anthropic-compatible API](https://handbook.modular.com/model-interaction/anthropic-compatible-api) | same |
| [Prompt engineering](https://handbook.modular.com/model-interaction/prompt-engineering) | K2 / context-caching |
| [Inference parameters](https://handbook.modular.com/model-interaction/inference-parameters) | llm-from-scratch sampling (done) |

### Infra & ops → I11–I14 / observability

| Page | TODO / module |
|---|---|
| [LLM observability](https://handbook.modular.com/infrastructure-and-operations/comprehensive-observability) | **llm-observability-from-scratch** |
| [Distributed inference](https://handbook.modular.com/infrastructure-and-operations/distributed-inference) | **I7** |
| [Autoscaling and cold starts](https://handbook.modular.com/infrastructure-and-operations/fast-scaling) | **I14** |
| [Inference cost](https://handbook.modular.com/infrastructure-and-operations/build-and-maintenance-cost) | I11 / I12 |
| [InferenceOps](https://handbook.modular.com/infrastructure-and-operations/inferenceops-and-management) | **I13** |
| [Multi-model pipelines](https://handbook.modular.com/infrastructure-and-operations/multi-model-inference-pipelines) | K2 / cascades |
| [Multi-cloud / cross-region](https://handbook.modular.com/infrastructure-and-operations/multi-cloud-and-cross-region-inference) | optional |
| [What is inference infrastructure?](https://handbook.modular.com/infrastructure-and-operations/what-is-llm-inference-infrastructure) | README framing |
