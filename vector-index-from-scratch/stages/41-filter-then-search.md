# Stage 41: Filter, then search

**Edit:** `filters.py` → `pre_filter_search`

## Context

Pre-filtering keeps only the matching vectors and searches those. It is exact, and costs one score per match.

## Your task

Return scan over only the vectors whose metadata (meta[key]) matches where, with k and score.

## Example

```python
>>> meta = {'a': {'s': 1}, 'b': {'s': 2}}
>>> pre_filter_search((1.0,), {'a': (3.0,), 'b': (1.0,)}, meta, {'s': 2}, 1, dot)
[('b', 1.0)]
```

## Predict

> The filter matches 5% of a million vectors. How many scores does this search compute?

## Check

```bash
forja test vector-index-from-scratch --stage 41
```

Next: `forja stage vector-index-from-scratch 42`
