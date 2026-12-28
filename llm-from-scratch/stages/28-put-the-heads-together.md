# Stage 28: Put the heads together

**Edit:** `model.py` → `merge_heads`

## Context

After attention, each token needs its pieces back in one vector.

## Your task

Turn (B, heads, T, S) into (B, T, heads * S), undoing split_heads. S is the size of one head.

## Example

```python
>>> merge_heads(split_heads(x, 2))      # gives x back
```

## Predict

> The input is (2, 4, 10, 8). What is the output shape?

## Check

```bash
forja test llm-from-scratch --stage 28
```

Next: `forja stage llm-from-scratch 29`
