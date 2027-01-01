# Stage 29: Link a new node in one layer

**Edit:** `hnsw.py` → `link_layer`

## Context

Inserting a node, in each of its layers: find its nearest nodes, link the closest, and prune the neighbours that now have too many links.

## Your task

cap is 2 * M in layer 0, M above. search_layer from entries with ef, using key's vector as the query. Take the best cap keys, connect them to key, prune each of them to cap. Return those keys, best first.

## Example

```python
>>> g = new_graph(1); g['vectors'].update(a=(0.0,), k=(1.0,))
>>> link_layer(g, 'k', ['a'], 0, 4, lambda x, y: -abs(x[0] - y[0]))
['a']
```

## Predict

> Why does layer 0 allow twice as many links?

## Check

```bash
forja test vector-index-from-scratch --stage 29
```

Next: `forja stage vector-index-from-scratch 30`
