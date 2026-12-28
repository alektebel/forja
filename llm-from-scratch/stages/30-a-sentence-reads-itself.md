# Stage 30: A sentence reads itself

**Edit:** `model.py` → `self_attention`

## Context

Queries, keys and values all come from the same tokens, through three matrices the model learns.

## Your task

Take x @ w['query'], x @ w['key'] and x @ w['value'], split each into heads, apply rope (your rotate, for arrays) to queries and keys, attend, merge the heads, and @ w['out'].

## Example

```python
>>> self_attention(x, w, heads=2).shape == x.shape
True
```

## Predict

> Why should the values not be rotated?

## Check

```bash
forja test llm-from-scratch --stage 30
```

Next: `forja stage llm-from-scratch 31`
