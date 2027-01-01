# Stage 25: Keep the closest neighbours

**Edit:** `hnsw.py` → `prune`

## Context

A node gets new neighbours with every insertion. Past a cap, each hop would score too many. Keep the closest, and keep the graph undirected.

## Your task

If node has more than cap neighbours in layer, keep the cap with the highest score(node's vector, neighbour's vector). For each dropped one, remove the link from both ends.

## Example

```python
>>> g = new_graph(2); connect(g, 'n', ['a', 'b'], 0); g['vectors'].update(n=(0.0,), a=(1.0,), b=(5.0,))
>>> prune(g, 'n', 0, 1, lambda x, y: -abs(x[0] - y[0])); neighbours(g, 'b', 0)
[]
```

## Predict

> n drops b. If b keeps its link to n, which walks still pass through n?

## Check

```bash
forja test vector-index-from-scratch --stage 25
```

Next: `forja stage vector-index-from-scratch 26`
