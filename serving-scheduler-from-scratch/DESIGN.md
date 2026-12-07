# serving-scheduler-from-scratch design

## Thesis (one sentence)

After this course you can predict — from arrivals, lengths, and a token
budget — why static batching wastes work on padding and finished slots, why
continuous (iteration-level) batching raises useful tokens/tick, and why an
unchunked prefill creates the starvation curve a throughput number hides.

## Mechanism table

| File | Mechanism | Thing people get wrong | Source |
|---|---|---|---|
| `world.py` | Provided: `Request`, integer token budget, run result records | — (not an exercise) | — |
| `static.py` | Fixed-size batches; rectangular pad; batch waits for slowest | Counting padded / finished-slot tokens as useful throughput | [Modular: static](https://handbook.modular.com/inference-optimization/static-dynamic-continuous-batching), [HF continuous batching](https://huggingface.co/blog/continuous_batching) § batched generation |
| `dynamic.py` | Batch on size **or** wait window; still batch-level completion | Believing dynamic batching frees short requests early | Modular: dynamic |
| `continuous.py` | Iteration-level schedule; ragged (no pad); swap on finish | Inserting a full new prefill into a decode batch without a budget (back to padding / stall) | HF § continuous batching; Modular: continuous |
| `chunked.py` | Cap prefill tokens per iter; mix with decode (decode-first) | Emitting TTFT before the last prompt chunk; chunk size 0 or ∞ | HF § chunked prefill; Modular § chunked prefill / SARATHI |
| `fairness.py` | Prefill-first vs decode-first policies; starvation curve | Optimising only tokens/tick while max ITL explodes | Modular chunked trade-off; Scaling Book inference intuition |
| `metrics.py` | TTFT, mean ITL, useful throughput, waste ratio | Using wall clock; conflating goodput with raw tokens processed | Modular metrics; JAX Scaling Book — Inference |

## Provided world

`world.py` is frozen: `Request(req_id, arrive, prompt_len, output_len)`,
`TOKEN_BUDGET`, `Active`, `RunResult`, helpers to build workloads. No network,
no GPU, no `time.time()` — one scheduler iteration is one tick; work is counted
in tokens against `TOKEN_BUDGET`.

## Limit-case ladder

1. **Static** works on equal-length requests → add a short+long pair → padding and
   finished-slot waste appear.
2. **Dynamic** cuts wait-for-full-batch → short request still stuck until batch
   max output finishes.
3. **Continuous** swaps on EOS, ragged accounting → useful tokens/tick rises;
   a long unchunked prefill stalls every decode (ITL spike).
4. **Chunked + decode-first** keeps decodes moving between prefill chunks →
   ITL drops; TTFT only after the last chunk.
5. **Fairness curve** — plot/list (policy → max ITL, throughput); prefill-first
   wins throughput in a crafted trace while starving decodes.

## Deliberately out of scope

- Real GPU kernels, CUDA graphs, `torch.compile` static shapes
- PagedAttention / KV block allocator (vllm-engine / A3)
- Speculative decoding (I8), PD disaggregation, prefix cache (A3)
- Network, multi-replica routing (I11)

## Session plan (agent chunks)

| Session | Delivers | Exit gate |
|---|---|---|
| 0 | DESIGN.md, SESSION.md | this file |
| 1 | `world.py` + `static`/`dynamic`/`continuous` solutions + checks | checks for those PASS on solutions copy |
| 2 | `chunked`/`fairness`/`metrics` + full `check.py` | all checks PASS on solutions copy |
| 3 | `_build/hints.py`, templates, `_build/mutations.py` | templates all TODO; mutations all CAUGHT |
| 4 | README, solutions/README, root README line, clean pycache | `python3 check.py` usable |

## Resources used

- https://huggingface.co/blog/continuous_batching
- https://handbook.modular.com/inference-optimization/static-dynamic-continuous-batching
- https://jax-ml.github.io/scaling-book/inference/
- Style: `aws-from-scratch/`, `llm-from-scratch/`
