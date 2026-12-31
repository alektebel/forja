# Stage 81: Only the last few

**Edit:** `heads.py` → `window_mask`

## Context

Sliding windows keep the last W tokens. MiMo V2.6 has 128-token windows in most layers, and full attention in one of every few. Mistral and LFM3 use them too.

## Your task

Return a bool (queries, keys) mask, True where a query may NOT look: the future, and keys `width` or more positions back. The queries are the newest tokens, as in causal_mask.

## Example

```python
>>> window_mask(3, 3, 2).astype(int)
array([[0, 1, 1],
       [0, 0, 1],
       [1, 0, 0]])
```

## Predict

> Does the window count the token itself?

## Check

```bash
forja test llm-from-scratch --stage 81
```

Next: `forja stage llm-from-scratch 82`
