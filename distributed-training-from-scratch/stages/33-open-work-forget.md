# Stage 33: Open, work, forget

**Edit:** `shards.py` → `forward`

## Context

Now all layers in this way. At each moment, only one layer is whole.

## Your task

Do the same as forward in one.py. But for each layer, first open it with your piece and its shape. Do not keep the opened weights. Return the last output, and the list of what was saved.

## Example

```python
>>> layers, params = small(); x, y = examples(2, 5)
>>> pieces = Each([cut(params, rank, 3) for rank in range(3)])
>>> scores, saved = Cluster(3).run(forward, layers, pieces, shapes(params), x)[0]
>>> np.allclose(scores, Cluster(1).run(one.forward, layers, params, x)[0][0])
True
```

## Predict

> The machine waits while a layer is opened. How could you hide that?

## Check

```bash
forja test distributed-training-from-scratch --stage 33
```

Next: `forja stage distributed-training-from-scratch 34`
