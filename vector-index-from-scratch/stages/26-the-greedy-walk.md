# Stage 26: The greedy walk

**Edit:** `hnsw.py` → `greedy`

## Context

In the upper layers the search only needs a good place to go down. Walk: look at the neighbours, go to the best if it beats where you are, stop when none does.

## Your task

From start in layer, move to the neighbour with the highest score(query, its vector) while it beats the current node's score. Return the key where you stop.

## Example

```python
>>> g = new_graph(2); connect(g, 'a', ['b'], 0); g['vectors'].update(a=(0.0,), b=(2.0,))
>>> greedy(g, (3.0,), 'a', 0, lambda x, y: -abs(x[0] - y[0]))
'b'
```

## Predict

> The walk stops at a node with no better neighbour. Is it the best node in the layer?

## Check

```bash
forja test vector-index-from-scratch --stage 26
```

Next: `forja stage vector-index-from-scratch 27`
