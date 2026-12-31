# Stage 84: Two tiles become one

**Edit:** `heads.py` → `merge`

## Context

Two tiles of the same queries, over different keys. Their sums were measured from different best scores, so they cannot just be added.

## Your task

Return (m, l, o) over both: m is the larger of the two m. Multiply each tile's l and o by exp(its m - the new m), then add.

## Example

```python
>>> merge((np.array([[0.0]]), np.array([[1.0]]), np.array([[2.0]])), (np.array([[0.0]]), np.array([[1.0]]), np.array([[4.0]])))
(array([[0.]]), array([[2.]]), array([[6.]]))
```

## Predict

> Does the order of the tiles matter?

## Check

```bash
forja test llm-from-scratch --stage 84
```

Next: `forja stage llm-from-scratch 85`
