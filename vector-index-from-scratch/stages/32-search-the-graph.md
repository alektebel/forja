# Stage 32: Search the graph

**Edit:** `hnsw.py` → `hnsw_search`

## Context

A search does what an insertion does without linking: greedy down the upper layers from the entry, then a pool of ef in layer 0.

## Your task

ef < k: raise ValueError. Empty graph: []. Else greedy from the entry from its level down to layer 1, then search_layer in layer 0 with ef. Return the first k rows.

## Example

```python
>>> g = build_hnsw({'a': (1.0,), 'b': (2.0,)}, 4, 0, dot)
>>> hnsw_search(g, (1.0,), 1, 4, dot)
[('b', 2.0)]
```

## Predict

> ef is 50 and k is 10. How many rows come back?

## Check

```bash
forja test vector-index-from-scratch --stage 32
```

Next: `forja stage vector-index-from-scratch 33`
