# Stage 36: The whole step in pieces

**Edit:** `shards.py` → `train_step`

## Context

All parts are there. Nobody ever has the whole model, the whole gradient or the whole Adam, and the result is still the same.

## Your task

Use ahead, cross_entropy and backward. Join your pieces of the gradient to one vector, and clip it. adam.step takes your joined weights, the gradient and lr. Return your loss, and the new pieces, as a list with one vector for each layer.

## Example

```python
>>> layers, params = small(); x, y = examples(6, 6)
>>> async def work(me, x, y):
...     pieces = cut(params, me.rank, me.size)
...     adam = Adam(sum(len(piece) for piece in pieces))
...     return await train_step(me, layers, pieces, shapes(params), adam, x, y, 0.01, 1.0)
>>> loss, pieces = Cluster(3).run(work, Each(np.split(x, 3)), Each(np.split(y, 3)))[0]
>>> len(pieces) == len(layers)
True
```

## Predict

> Which numbers does one machine keep between two steps?

## Check

```bash
forja test distributed-training-from-scratch --stage 36
```

Next: `forja stage distributed-training-from-scratch 37`
