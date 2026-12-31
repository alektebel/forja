# Stage 10: And back again

**Edit:** `one.py` → `backward`

## Context

The gradient goes the same way back. Each layer turns the gradient of its output into the gradient of its input, and finds the gradients of its own weights on the way.

## Your task

Begin with the last layer and g. Call `await me.do(layer.backward, w, keep, g)`. It returns the next g and a dict of gradients. Return the last g, and the list of dicts, from the first layer to the last.

## Example

```python
>>> layers, params = small(); x, y = examples(2, 5)
>>> async def both(me):
...     scores, saved = await forward(me, layers, params, x)
...     return await backward(me, layers, params, saved, np.ones_like(scores))
>>> g, grads = Cluster(1).run(both)[0]
>>> g is None, list(grads[-1])
(True, ['gain', 'scores'])
```

## Predict

> Which layer finishes its gradients first, and which one last?

## Check

```bash
forja test distributed-training-from-scratch --stage 10
```

Next: `forja stage distributed-training-from-scratch 11`
