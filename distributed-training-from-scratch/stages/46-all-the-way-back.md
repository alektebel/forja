# Stage 46: All the way back

**Edit:** `wide.py` → `backward_all`

## Context

The last layer used the whole x, but only your columns of the scores. So its gradient of x is only a part, and so is its gain.

## Your task

Last layer: call its backward with me.do, add the gradients of x from all machines, and share the gain. Then backward for the layers in the middle. Then look_up_back. Return the gradients of your parts, from the first layer on.

## Example

```python
>>> layers, params = small(); x, y = examples(2, 5)
>>> async def work(me, params):
...     scores, saved = await forward_all(me, layers, params, x)
...     value, g = await loss(me, scores, y)
...     return await backward_all(me, layers, params, saved, g)
>>> grads = Cluster(2).run(work, Each([[cut(w, rank, 2) for w in params] for rank in range(2)]))[0]
>>> [list(grad)[0] for grad in grads]
['table', 'gain', 'gain', 'gain', 'gain', 'gain']
```

## Predict

> Which two sums would you forget most easily, because nothing crashes without them?

## Check

```bash
forja test distributed-training-from-scratch --stage 46
```

Next: `forja stage distributed-training-from-scratch 47`
