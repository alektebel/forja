# Stage 29: Attention on arrays

**Edit:** `model.py` → `attend`

## Context

The same attention you wrote on lists, now for every text and every head at once.

## Your task

Matrix-multiply (@) q by the keys with their last two axes swapped, divide by the root of the head size, fill the places given by causal_mask(number of queries, number of keys) with -inf, apply softmax, and matrix-multiply by v.

## Example

```python
>>> attend(q, k, v).shape      # all (B, H, T, S)
(B, H, T, S)
```

## Predict

> q and k are (2, 4, 10, 8). What is the shape of the scores?

## Check

```bash
forja test llm-from-scratch --stage 29
```

Next: `forja stage llm-from-scratch 30`
