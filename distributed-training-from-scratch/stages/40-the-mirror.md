# Stage 40: The mirror

**Edit:** `wide.py` → `backward`

## Context

The way back has the same form as the way forward: my part of the gradient of x, then a sum over all machines.

## Your task

layer.part_back(w, saved, g) returns the gradient of x from your part, and the gradients of your weights. Return g + the sum of the first ones, and the second ones with a shared gain.

## Example

```python
>>> layers, params = small(); x = np.ones((1, 3, 8)); g = np.ones((1, 3, 8))
>>> async def work(me, w):
...     y, saved = await forward(me, layers[2], w, x)
...     return await backward(me, layers[2], w, saved, g)
>>> gx, grads = Cluster(2).run(work, Each([cut(params[2], rank, 2) for rank in range(2)]))[0]
>>> gx.shape, grads["up"].shape
((1, 3, 8), (8, 16))
```

## Predict

> How many sums over all machines does one layer need for a whole step?

## Check

```bash
forja test distributed-training-from-scratch --stage 40
```

Next: `forja stage distributed-training-from-scratch 41`
