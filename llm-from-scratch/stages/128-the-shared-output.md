# Stage 128: The shared output

**Edit:** `ahead.py` → `scores`

## Context

Both predictions, of the next token and the one after, use the same final norm and the same embedding table.

## Your task

Return rmsnorm(x, params["norm"]) @ params["embed"].swap().

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> scores(init_params(cfg), Tensor(np.ones((1, 2, 8)))).shape
(1, 2, 11)
```

## Predict

> Why share them instead of a new table for t + 2?

## Check

```bash
forja test llm-from-scratch --stage 128
```

Next: `forja stage llm-from-scratch 129`
