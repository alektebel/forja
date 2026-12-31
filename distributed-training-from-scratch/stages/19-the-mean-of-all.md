# Stage 19: The mean of all

**Edit:** `copies.py` → `average`

## Context

The simplest way to use many machines: each has a copy of the model and its own rows. The mean of their gradients is the gradient of all rows. So all copies take the same step, and stay the same.

## Your task

Return the mean of everybody's gradients, in the same form as grads. Send them as one vector. shapes(grads) gives the shapes for unflatten.

## Example

```python
>>> Cluster(2).run(average, Each([[{"w": np.array([1.0])}], [{"w": np.array([4.0])}]]))
[[{'w': array([2.5])}], [{'w': array([2.5])}]]
```

## Predict

> The copies stay the same only if one more thing is the same. Which one?

## Check

```bash
forja test distributed-training-from-scratch --stage 19
```

Next: `forja stage distributed-training-from-scratch 20`
