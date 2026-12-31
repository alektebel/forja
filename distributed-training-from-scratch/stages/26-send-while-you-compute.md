# Stage 26: Send while you compute

**Edit:** `copies.py` → `early`

## Context

Now put it together: the network works while the machine computes. If sending a bucket takes less time than computing the next one, almost nothing of the sending is left to wait for.

## Your task

Do what gradients does. But go back layer by layer yourself, and give each gradient to reducer.ready(i, grad) at once. Return your own loss, and what reducer.finish() returns.

## Example

```python
>>> layers, params = small(); x, y = examples(4, 6)
>>> async def work(me):
...     return await early(me, layers, params, x, y, Reducer(me, buckets([1, 1, 1, 1, 1, 1], 2)))
>>> loss, grads = Cluster(2).run(work)[0]
>>> np.allclose(flatten(grads), flatten(Cluster(1).run(gradients, layers, params, x, y)[0][1]))
True
```

## Predict

> Sending takes longer than computing. How long does a step take then?

## Check

```bash
forja test distributed-training-from-scratch --stage 26
```

Next: `forja stage distributed-training-from-scratch 27`
