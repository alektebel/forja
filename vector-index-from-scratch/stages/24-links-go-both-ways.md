# Stage 24: Links go both ways

**Edit:** `hnsw.py` → `connect`

## Context

The graph stores, for each node and layer, a set of neighbours: graph['links'][(key, layer)]. A link from a to b with no way back lets a walk in and not out.

## Your task

For each key in others, add other to key's links in layer, and key to other's. Create a set where there is none; keep what is there.

## Example

```python
>>> g = new_graph(4); connect(g, 'a', ['b'], 0)
>>> neighbours(g, 'b', 0)
['a']
```

## Predict

> After connect(g, 'a', ['b'], 0), what are the neighbours of b in layer 1?

## Check

```bash
forja test vector-index-from-scratch --stage 24
```

Next: `forja stage vector-index-from-scratch 25`
