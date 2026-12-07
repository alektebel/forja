# Serving Scheduler From Scratch

Learn why serving engines schedule **per iteration**, not per batch — by
implementing static, dynamic, and continuous batching, then chunked prefill and
the starvation curve a throughput number hides.

## Scope, honestly

A production engine (vLLM, SGLang, MAX) is also a KV allocator, a CUDA graph
cache, and a distributed runtime. This directory isolates the **scheduler
ladder**: how requests are grouped, how padding wastes work, how iteration-level
swap raises useful tokens/tick, and why an unchunked prefill stalls every
decode stream.

One mechanism deeply beats nine gestured at.

| File | The mechanism | The thing people get wrong |
|---|---|---|
| `world.py` | Provided: requests, token budget, run records | — (not an exercise) |
| `static.py` | Fixed-size rectangular batches | Counting pad / finished slots as useful throughput |
| `dynamic.py` | Size **or** wait-window admission | Believing short requests leave when they EOS |
| `continuous.py` | Iteration-level ragged schedule | Stuffing a full prefill with no budget (or padding) |
| `chunked.py` | Prefill capped per tick; decode-first mix | TTFT before the last prompt chunk; ignoring `max_chunk` |
| `fairness.py` | Prefill-first vs decode-first curve | Optimising only tokens/tick while max ITL explodes |
| `metrics.py` | TTFT, ITL, waste, useful/tick (basis points) | Wall clocks and float ratios in the grader |

**10 graded checks.** Mutation table: 10 planted bugs, all must be CAUGHT.

---

## How to use this directory

```bash
cd serving-scheduler-from-scratch
python3 check.py            # what to build next
python3 check.py --all      # every step
```

Templates are at the top level. Complete versions are in `solutions/`.
`world.py` is provided — do not rewrite it.

```
  ✗  1. static.py      padding and finished slots are waste
      with prompts 2 and 8, rectangular prefill is 2*8=16 slots but only
      10 prompt tokens are real — expect waste >= 6, got 0
```

---

## The ladder

### `static.py` — wait for B, then for the slowest

Form batches of size `batch_size`. Prefill a rectangle `(B, max_prompt)` —
padding counts. Decode `max_output` steps charging **B tokens every step** even
after short requests finish.

**Limit case:** prompts 2 and 8 in one batch → at least 6 wasted prefill slots.

### `dynamic.py` — admission only

Flush a buffer when it is full **or** when the next arrival is more than
`window` ticks after the first (`>` not `>=`). Execution of a sealed batch is
still static: short waits for long.

### `continuous.py` — swap on finish, no pad

Each tick: decode-first (1 token each), then whole prefills that fit the
remaining budget. Ragged accounting → `wasted_tokens == 0`. Prompts larger than
the budget raise and point at `chunked.py`.

### `chunked.py` — long prompts without stalling the fleet

Cap prefill at `max_chunk` tokens per request per tick. First output token only
after `prompt_done == prompt_len`. Decode-first keeps a live stream's ITL small
while a fat prompt chunks in.

### `fairness.py` — the starvation curve

Same loop with `prefer=prefill_first|decode_first`. Return
`(policy, useful_per_tick_bp, max_ITL)`. Prefill-first can look fine on
throughput while max ITL jumps — that curve is the lesson.

### `metrics.py` — integers only

Basis-point ratios; mean/max TTFT and ITL from the run record.

---

## Where it stops

- PagedAttention / block tables → rebuild `vllm-engine` or A3
- Speculative decoding → I8
- Prefill–decode disaggregation, prefix cache → Modular handbook + A3
- Real GPU kernels / Triton → I6
- Load-test harness / SLO goodput → I12 + AIPerf ideas

---

## Resources

- [Continuous batching (Hugging Face)](https://huggingface.co/blog/continuous_batching)
- [Modular: static / dynamic / continuous + chunked prefill](https://handbook.modular.com/inference-optimization/static-dynamic-continuous-batching)
- [JAX Scaling Book — Inference](https://jax-ml.github.io/scaling-book/inference/)
- Design notes: `DESIGN.md` · multi-session log: `SESSION.md`

## Mutations

| Step | Planted bug |
|---|---|
| 1 | Static counts padding as useful |
| 2 | Static starts at first arrival, not last |
| 3 | Dynamic window uses `>=` instead of `>` |
| 4 | Dynamic runs sealed batch as size-1 |
| 5 | Continuous charges a fake pad token |
| 6 | Continuous accepts prompts larger than budget |
| 7 | Chunked sets TTFT on first prefill chunk |
| 8 | Chunked ignores `max_chunk` |
| 9 | Fairness curve swaps bp and max ITL columns |
| 10 | Metrics zeroes `wasted_tokens` |
