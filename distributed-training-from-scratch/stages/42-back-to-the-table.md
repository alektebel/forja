# Stage 42: Back to the table

**Edit:** `wide.py` → `look_up_back`

## Context

On the way back, each row of the table gets the gradients of all places where its letter stood. You care only for your rows, so there is nothing to send.

## Your task

g has a gradient for each place in ids. Return an array like your table: in each row the sum of the gradients of all places with this letter.

## Example

```python
>>> me = SimpleNamespace(rank=0, size=2)
>>> look_up_back(me, np.zeros((10, 1)), np.array([3, 3, 15]), np.array([[1.0], [2.0], [9.0]]))[3]
array([3.])
```

## Predict

> The letter e comes 12 times. What would `grad[ids] += g` do?

## Check

```bash
forja test distributed-training-from-scratch --stage 42
```

Next: `forja stage distributed-training-from-scratch 43`
