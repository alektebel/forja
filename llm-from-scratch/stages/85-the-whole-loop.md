# Stage 85: The whole loop

**Edit:** `heads.py` → `tiled`

## Context

For each tile of queries, go through the tiles of keys that it may see, and merge. Divide by l only at the very end. The answer is exact: no score is skipped.

## Your task

q, k, v: one head, (T, S). For each start i of a query tile: tile with keys 0 to size, then merge the tiles from size up to the diagonal. Return all rows o / l, joined.

## Not in this stage

- On a GPU the tiles run at the same time; here they run one after the other.

## Example

```python
>>> q = np.eye(4); out = tiled(q, q, q, 2)
>>> out.shape, out[0].tolist()
((4, 4), [1.0, 0.0, 0.0, 0.0])
```

## Predict

> With T = 1024 and tiles of 64, how many scores exist at one moment, and how many without tiles?

## Check

```bash
forja test llm-from-scratch --stage 85
```

Next: `forja stage llm-from-scratch 86`
