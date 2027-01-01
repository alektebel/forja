# Stage 43: Ask again for more

**Edit:** `filters.py` → `overfetch_search`

## Context

The usual repair of post-filtering: ask for more rows until enough match. Its cost grows as the filter gets rarer.

## Your task

Post-filter with fetch = k. While fewer than k rows match and fetch < n, double fetch and ask again. Return the first k matching rows.

## Example

```python
>>> meta = {'a': {'s': 1}, 'b': {'s': 2}}
>>> overfetch_search(lambda q, k: [('a', 3.0), ('b', 1.0)][:k], meta, {'s': 2}, 0, 1, 2)
[('b', 1.0)]
```

## Predict

> Only 2 of 100 vectors match and k = 5. What fetch sizes are asked for, and how many rows come back?

## Check

```bash
forja test vector-index-from-scratch --stage 43
```

Next: `forja stage vector-index-from-scratch 44`
