# Stage 23: Draw a level

**Edit:** `hnsw.py` → `draw_level`

## Context

HNSW puts every node in layer 0 and a few in higher layers, fewer at each level: the top layers are a coarse map. A node's level is drawn once, at random.

## Your task

Return floor(-ln(u) / ln(M)) for u in (0, 1]. M <= 1 has no such distribution: raise ValueError.

## Example

```python
>>> draw_level(0.005, 10)
2
```

## Predict

> With M = 4, what share of the nodes are at level 1 or above?

## Check

```bash
forja test vector-index-from-scratch --stage 23
```

Next: `forja stage vector-index-from-scratch 24`
