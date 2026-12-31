# Stage 27: Why keep it four times?

**Edit:** `shards.py` → `share_update`

## Context

Adam keeps two numbers for each weight, m and v, and all copies are the same. That is memory for nothing. Let each machine keep one piece, and update only that. This is the first step of ZeRO.

## Your task

flat has all weights, grad the whole mean gradient. Take your piece of both, with slices. adam.step gives the new weights of your piece. Return all new weights, from all machines.

## Example

```python
>>> async def work(me):
...     adam = Adam(2)                  # only my 2 of 4 numbers
...     return await share_update(me, np.zeros(4), np.array([1.0, -1, 1, -1]), adam, 0.1)
>>> Cluster(2).run(work)[0].round(3)
array([-0.1,  0.1, -0.1,  0.1])
```

## Predict

> Why can you cut Adam into pieces, but not a layer?

## Check

```bash
forja test distributed-training-from-scratch --stage 27
```

Next: `forja stage distributed-training-from-scratch 28`
