# Stage 21: Add up

**Edit:** `tensor.py` → `Tensor.sum`

## Context

The loss is one number, but a model gives thousands. A sum brings them together. On the way back, each of them gets the same grad.

## Your task

Return the sum of all numbers, or with `axis` the sums along this axis. In that case keep the axis, with size 1. `back` stretches the grad to the shape of self.

## Example

```python
>>> x = Tensor([[1, 2], [3, 4]])
>>> x.sum(1).data
array([[3.],
       [7.]])
>>> x.sum().back(np.array(1.0))[0].shape
(2, 2)
```

## Predict

> Stretching and summing: which earlier stage did the same in the other direction?

## Check

```bash
forja test autograd-from-scratch --stage 21
```

Next: `forja stage autograd-from-scratch 22`
