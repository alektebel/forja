# Stage 30: Insert a node

**Edit:** `hnsw.py` → `insert`

## Context

One insertion: store the vector and level, walk down from the entry point to the new node's level, then link it in every layer it shares with the graph.

## Your task

Store the vector (tuple) and level. First node: it is the entry; done. Else greedy from the entry down each layer above level; then from min(level, top) to 0, link_layer, its result is the next entries. A higher level becomes the entry.

## Example

```python
>>> g = new_graph(2); insert(g, 'a', (0.0,), 0, 8, dot); insert(g, 'b', (1.0,), 3, 8, dot)
>>> g['entry'], neighbours(g, 'a', 0)
('b', ['b'])
```

## Predict

> A node at level 2 goes into a graph whose top is level 1. In which layers does it get links?

## Check

```bash
forja test vector-index-from-scratch --stage 30
```

Next: `forja stage vector-index-from-scratch 31`
