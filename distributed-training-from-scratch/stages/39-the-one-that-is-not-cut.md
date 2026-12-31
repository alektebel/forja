# Stage 39: The one that is not cut

**Edit:** `wide.py` → `share_gain`

## Context

`gain` is whole on every machine, but each saw only its own heads or neurons. So each has only a part of the gradient of gain. If you forget this, the copies of gain slowly drift apart.

## Your task

Return a dict like grads, in which `gain` is the sum over all machines. The others stay. Do not change grads itself.

## Example

```python
>>> grads = [{"gain": np.array([1.0]), "up": 7}, {"gain": np.array([2.0]), "up": 8}]
>>> Cluster(2).run(share_gain, Each(grads))
[{'gain': array([3.]), 'up': 7}, {'gain': array([3.]), 'up': 8}]
```

## Predict

> Here it is the sum, and in average it was the mean. Why?

## Check

```bash
forja test distributed-training-from-scratch --stage 39
```

Next: `forja stage distributed-training-from-scratch 40`
