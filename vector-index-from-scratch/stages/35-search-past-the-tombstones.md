# Stage 35: Search past the tombstones

**Edit:** `hnsw.py` → `search_alive`

## Context

Deleted nodes are still walked through, but must not be returned. If the best 6 are deleted, the top 5 has none left to give.

## Your task

d is the number of tombstones. Call hnsw_search with k + d and ef + d, drop the deleted keys, return the first k rows.

## Example

```python
>>> g = build_hnsw({'a': (1.0,), 'b': (2.0,)}, 4, 0, dot); delete(g, 'b')
>>> search_alive(g, (1.0,), 1, 1, dot)
[('a', 1.0)]
```

## Predict

> 30% of the nodes are deleted. What happens to the cost of each search, and when would you rebuild?

## Check

```bash
forja test vector-index-from-scratch --stage 35
```

Next: `forja stage vector-index-from-scratch 36`
