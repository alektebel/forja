# Stage 34: Open, back, close

**Edit:** `shards.py` → `backward`

## Context

On the way back each layer is opened again, because its gradient needs the weights. Then its own gradient is closed.

## Your task

Do the same as backward in one.py. But open each layer before it works, and close its gradient after that. Return g, and the list of your pieces of the mean gradients, from the first layer on.

## Example

```python
>>> layers, params = small(); x, y = examples(2, 5)
>>> async def work(me):
...     pieces = cut(params, me.rank, me.size)
...     scores, saved = await forward(me, layers, pieces, shapes(params), x)
...     return await backward(me, layers, pieces, shapes(params), saved, scores)
>>> g, mine = Cluster(2).run(work)[0]
>>> [len(piece) for piece in mine] == [len(piece) for piece in cut(params, 0, 2)]
True
```

## Predict

> Could you keep the layers open from the way forward?

## Check

```bash
forja test distributed-training-from-scratch --stage 34
```

Next: `forja stage distributed-training-from-scratch 35`
