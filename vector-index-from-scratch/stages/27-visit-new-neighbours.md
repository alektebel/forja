# Stage 27: Visit new neighbours

**Edit:** `hnsw.py` → `visit`

## Context

The wider walk in layer 0 must score each node once. It keeps a set of the nodes it has seen.

## Your task

Return [(score(query, vector), key)] for each neighbour of node in layer (sorted order) that is not in seen, and add each of them to seen.

## Example

```python
>>> g = new_graph(2); connect(g, 'a', ['b', 'c'], 0); g['vectors'].update(b=(1.0,), c=(2.0,))
>>> visit(g, (1.0,), 'a', 0, {'a', 'b'}, dot)
[(2.0, 'c')]
```

## Predict

> Without adding to seen, how often is a node with 3 seen neighbours scored?

## Check

```bash
forja test vector-index-from-scratch --stage 27
```

Next: `forja stage vector-index-from-scratch 28`
