# Stage 64: As if nothing had happened

**Edit:** `survive.py` → `resume`

## Context

To go on, you need more than the weights: also m, v and the number of steps of Adam. Many programs forget them, and the loss jumps after each start.

## Your task

If there is no checkpoint, return (0, flatten(params), a new Adam for your piece). Otherwise load the newest one, set adam.m, adam.v and adam.t, and collect all weights. Return the step, all weights and adam.

## Example

```python
>>> params = small()[1]
>>> step, flat, adam = Cluster(2).run(resume, tempfile.mkdtemp(), params)[0]
>>> step, len(flat), len(adam.m)
(0, 1912, 956)
```

## Predict

> Adam has made one step for each training step. So where do you find adam.t?

## Check

```bash
forja test distributed-training-from-scratch --stage 64
```

Next: `forja stage distributed-training-from-scratch 65`
