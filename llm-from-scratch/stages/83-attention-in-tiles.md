# Stage 83: Attention in tiles

**Edit:** `heads.py` → `tile`

## Context

FlashAttention (Dao, 2022) never writes the T x T scores to slow memory. It computes them in tiles that fit in fast memory, and keeps three things per query: the best score m, l, and o.

## Your task

Arrays. Scores q @ k.T / sqrt(S). Hide keys whose position (first_k + j) is after the query's (first_q + i). m: best score per query, shape (queries, 1). p = exp(scores - m). Return (m, p summed per query, p @ v).

## Example

```python
>>> m, l, o = tile(np.zeros((1, 2)), np.zeros((3, 2)), np.ones((3, 1)), 5, 0)
>>> l, o
(array([[3.]]), array([[3.]]))
```

## Predict

> Why subtract m before exp?

## Check

```bash
forja test llm-from-scratch --stage 83
```

Next: `forja stage llm-from-scratch 84`
