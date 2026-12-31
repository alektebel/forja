# Stage 52: Two ways at once

**Edit:** `grid.py` → `gradients`

## Context

Now all rows of the grid compute with their own rows of data, and each machine only with its part of the layers.

## Your task

In your row: forward_all, loss and backward_all from wide.py. In your column: average the gradients. Return the mean loss of your column, as a float, and the gradients.

## Example

```python
>>> layers, params = small(); x, y = examples(4, 6)
>>> parts = Each([[wide.cut(w, rank % 2, 2) for w in params] for rank in range(4)])
>>> rows = Each([slice(0, 2), slice(0, 2), slice(2, 4), slice(2, 4)])
>>> async def work(me, params, rows):
...     return await gradients(me, layers, params, x[rows], y[rows], 2)
>>> len({round(value, 9) for value, _ in Cluster(4).run(work, parts, rows)})
1
```

## Predict

> Which team talks more often in one step?

## Check

```bash
forja test distributed-training-from-scratch --stage 52
```

Next: `forja stage distributed-training-from-scratch 53`
