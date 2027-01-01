# Stage 42: Search, then filter

**Edit:** `filters.py` → `post_filter_search`

## Context

Post-filtering asks the (approximate) index for the top k and drops what does not match. With a rare filter, the top k may hold none.

## Your task

Call search(query, k) once and return its rows whose key's metadata matches where.

## Example

```python
>>> meta = {'a': {'s': 1}, 'b': {'s': 2}}
>>> post_filter_search(lambda q, k: [('a', 3.0), ('b', 1.0)][:k], meta, {'s': 2}, 0, 1)
[]
```

## Predict

> 1 vector in 20 matches. You ask for the top 10. How many rows do you expect back?

## Check

```bash
forja test vector-index-from-scratch --stage 42
```

Next: `forja stage vector-index-from-scratch 43`
