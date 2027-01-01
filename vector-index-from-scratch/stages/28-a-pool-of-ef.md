# Stage 28: A pool of ef

**Edit:** `hnsw.py` → `search_layer`

## Context

The greedy walk stops at the first node with no better neighbour. HNSW keeps a pool of the ef best nodes seen, so a worse node can still lead somewhere better.

## Your task

Pool and to-do start as the entries. Take the best to-do; stop if the pool is full (ef) and it is worse than the pool's worst. Visit its neighbours; each that fits the pool joins both; trim the pool to ef. Return the pool as (key, score), best first.

## Example

```python
>>> g = new_graph(2); connect(g, 'a', ['b'], 0); g['vectors'].update(a=(0.0,), b=(2.0,))
>>> search_layer(g, (3.0,), ['a'], 2, 0, lambda x, y: -abs(x[0] - y[0]))
[('b', -1.0), ('a', -3.0)]
```

## Predict

> ef = 1 turns this into which walk you already wrote?

## Check

```bash
forja test vector-index-from-scratch --stage 28
```

Next: `forja stage vector-index-from-scratch 29`
