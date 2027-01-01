# Stage 33: What HNSW costs in memory

**Edit:** `hnsw.py` → `hnsw_bytes`

## Context

HNSW's speed is paid for in links: every node stores up to 2M neighbours in layer 0, more in the layers above.

## Your task

Return bytes per vector: dim floats (FLOAT_BYTES each) plus the node's share of all stored links (ID_BYTES each; every key in every set of graph['links'] counts).

## Example

```python
>>> g = new_graph(2); connect(g, 'a', ['b'], 0); g['vectors'].update(a=(0.0,), b=(1.0,))
>>> hnsw_bytes(g, 1)
8.0
```

## Predict

> M = 16 and 16 floats: roughly how many bytes a vector, against 64 for the vector alone?

## Check

```bash
forja test vector-index-from-scratch --stage 33
```

Next: `forja stage vector-index-from-scratch 34`
