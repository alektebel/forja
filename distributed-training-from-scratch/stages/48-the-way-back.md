# Stage 48: The way back

**Edit:** `line.py` → `back`

## Context

The gradient runs from the last machine to the first.

## Your task

The last machine starts with g, and all others receive it from the machine after them. Run backward from one.py. Send the gradient of your input to the machine before you, if there is one. Return your gradients.

## Example

```python
>>> layers, params = small(); x, y = examples(2, 5)
>>> async def work(me, layers, params):
...     out, saved = await feed(me, layers, params, x)
...     return await back(me, layers, params, saved, out)
>>> mine = lambda things: Each([things[:3], things[3:]])
>>> [len(grads) for grads in Cluster(2).run(work, mine(layers), mine(params))]
[3, 3]
```

## Predict

> What does this way send, compared with wide layers?

## Check

```bash
forja test distributed-training-from-scratch --stage 48
```

Next: `forja stage distributed-training-from-scratch 49`
