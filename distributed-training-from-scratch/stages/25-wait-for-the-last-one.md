# Stage 25: Wait for the last one

**Edit:** `copies.py` → `Reducer.finish`

## Context

All layers are computed, but some buckets are still travelling. Nobody may change a weight before all of them have arrived.

## Your task

Await each job. It returns the averaged gradients of its bucket, in the order of the bucket. Put them into self.grads. Return a list with the gradients of all layers, from layer 0 on.

## Example

```python
>>> async def work(me):
...     reducer = Reducer(me, [[1], [0]])
...     reducer.ready(1, {"w": np.array([me.rank])}); reducer.ready(0, {"w": np.array([5])})
...     return await reducer.finish()
>>> Cluster(2).run(work)[0]
[{'w': array([5.])}, {'w': array([0.5])}]
```

## Predict

> Why is a job awaited here, and not where it was started?

## Check

```bash
forja test distributed-training-from-scratch --stage 25
```

Next: `forja stage distributed-training-from-scratch 26`
