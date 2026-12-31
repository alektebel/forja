# Stage 23: Off it goes

**Edit:** `copies.py` → `Reducer.launch`

## Context

A bucket can leave while the machine computes the next layer. But all machines must send their buckets in the same order, or they would add layer 3 of one to layer 5 of another.

## Your task

self.jobs has one entry for each bucket that has left. Look at the next bucket. If all its layers are in self.grads, call self.me.start(average, list of these gradients), and append the job. Go on until a bucket is not full.

## Example

```python
>>> me = SimpleNamespace(start=lambda f, grads: print("off:", grads))
>>> reducer = Reducer(me, [[2, 1], [0]])
>>> reducer.grads = {0: "g0", 2: "g2"}; reducer.launch()
>>> reducer.grads[1] = "g1"; reducer.launch()
off: ['g2', 'g1']
off: ['g0']
```

## Predict

> In the example, g0 was ready before g1. Why did it have to wait?

## Check

```bash
forja test distributed-training-from-scratch --stage 23
```

Next: `forja stage distributed-training-from-scratch 24`
