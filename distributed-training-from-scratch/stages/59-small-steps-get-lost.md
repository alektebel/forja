# Stage 59: Small steps get lost

**Edit:** `short.py` → `Master.step`

## Context

Late in training, a weight of 1 changes by 0.0001. In bf16, 1 + 0.0001 is 1. All steps are lost, and the model stops to learn, without an error.

## Your task

self.adam.step(weights, grad, lr) returns new weights. Use it with self.exact, and keep the result there. Return the short copy.

## Example

```python
>>> master = Master(np.array([1.0]), Adam(1))
>>> [float(master.step(np.array([1.0]), 0.001)[0]) for _ in range(4)]
[1.0, 0.99609375, 0.99609375, 0.99609375]
>>> master.exact.round(4)
array([0.996])
```

## Predict

> How would the list look without self.exact?

## Check

```bash
forja test distributed-training-from-scratch --stage 59
```

Next: `forja stage distributed-training-from-scratch 60`
