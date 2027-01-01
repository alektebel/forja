# Stage 132: One block, many times

**Edit:** `looped.py` → `passes`

## Context

A looped model has one block and runs it again and again. More passes, more thought, no more weights.

## Your task

x = embed. w = params["blocks"][0]. `times` times: x = block(x, w, self_attention). Return the list of x after each pass.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> len(passes(init_params(cfg), cfg, np.array([[1, 2]]), 3))
3
```

## Predict

> Two different blocks, or one block twice: which has more weights, and which does more work?

## Check

```bash
forja test llm-from-scratch --stage 132
```

Next: `forja stage llm-from-scratch 133`
