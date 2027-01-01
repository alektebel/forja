# Stage 31: Build the graph

**Edit:** `hnsw.py` → `build_hnsw`

## Context

Build = insert every vector in order, each at a level drawn from a seeded random generator, so the same seed builds the same graph.

## Your task

Start from new_graph(M) and rng = random.Random(seed). For each key, vector: insert at level draw_level(1.0 - rng.random(), M), with ef_construction and score. Return the graph.

## Example

```python
>>> g = build_hnsw({'a': (1.0,), 'b': (2.0,)}, 4, 0, dot)
>>> neighbours(g, 'a', 0)
['b']
```

## Predict

> Why 1.0 - rng.random() and not rng.random()?

## Check

```bash
forja test vector-index-from-scratch --stage 31
```

Next: `forja stage vector-index-from-scratch 32`
