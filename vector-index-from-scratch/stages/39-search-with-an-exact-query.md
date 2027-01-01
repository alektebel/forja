# Stage 39: Search with an exact query

**Edit:** `quant.py` → `int8_search`

## Context

The query is not stored, so it can stay exact. Quantizing it too adds a second error, and clamps its values to the data's range.

## Your task

index is int8_index(vectors): {'lo', 'step', 'codes'}. Restore every stored vector with dequantize and return scan of the exact query over them.

## Example

```python
>>> idx = int8_index({'a': (0.0,), 'b': (1.0,)})
>>> int8_search(idx, (2.0,), 1, dot)
[('b', 2.0)]
```

## Predict

> The query has a value of 3 where the data spans 0..1. What does quantizing it do?

## Check

```bash
forja test vector-index-from-scratch --stage 39
```

Next: `forja stage vector-index-from-scratch 40`
