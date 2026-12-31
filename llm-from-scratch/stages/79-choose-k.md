# Stage 79: Choose k

**Edit:** `heads.py` → `keep_best`

## Context

Each query keeps its best k keys of the past. Early tokens have fewer than k: they keep all.

## Your task

scores: (B, T, T). Return a bool mask, True where a query may NOT look: every future key, and every past key that is not among its k best. Of equal scores, the earlier key wins.

## Example

```python
>>> keep_best(np.array([[[1.0, 0.0], [1.0, 2.0]]]), 1).astype(int)
array([[[0, 1],
        [1, 0]]])
```

## Predict

> Top-k first, causal mask after: what goes wrong?

## Check

```bash
forja test llm-from-scratch --stage 79
```

Next: `forja stage llm-from-scratch 80`
