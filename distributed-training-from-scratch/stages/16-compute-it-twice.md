# Stage 16: Compute it twice

**Edit:** `one.py` → `light`

## Context

What the layers save needs more memory than the weights. You can forget it, keep only the input of each layer, and compute the rest again when you need it. It is called checkpointing.

## Your task

Return the same as gradients. On the way forward, keep only the input of each layer. On the way back, call layer.forward again with that input, just before layer.backward. Never keep what more than one layer saved.

## Example

```python
>>> layers, params = small(); x, y = examples(4, 6)
>>> cluster = Cluster(1)
>>> a = cluster.run(gradients, layers, params, x, y)[0]; short = cluster.now
>>> b = cluster.run(light, layers, params, x, y)[0]
>>> np.allclose(flatten(a[1]), flatten(b[1])), round(cluster.now / short, 1)
(True, 1.3)
```

## Predict

> Each layer now works forward twice, and back once. Why does it not take twice as long?

## Check

```bash
forja test distributed-training-from-scratch --stage 16
```

Next: `forja stage distributed-training-from-scratch 17`
