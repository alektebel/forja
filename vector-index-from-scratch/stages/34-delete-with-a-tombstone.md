# Stage 34: Delete with a tombstone

**Edit:** `hnsw.py` → `delete`

## Context

Deleting a node by removing its links cuts the paths other nodes need, and recall drops without an error. A tombstone marks it deleted and leaves the graph alone.

## Your task

Add key to graph['deleted']. Leave its vector and links. A key not in the graph: raise KeyError.

## Example

```python
>>> g = build_hnsw({'a': (1.0,), 'b': (2.0,)}, 4, 0, dot); delete(g, 'a')
>>> g['deleted'], neighbours(g, 'b', 0)
({'a'}, ['a'])
```

## Predict

> A node in the middle of a chain is unlinked. What happens to the nodes behind it?

## Check

```bash
forja test vector-index-from-scratch --stage 34
```

Next: `forja stage vector-index-from-scratch 35`
