# Stage 24: Turn the axes

**Edit:** `tensor.py` → `Tensor.transpose`

## Context

Attention compares every place with every other one. For that, one matrix has to be turned. Going back means turning it back.

## Your task

Return the array with its axes in the order `axes`. `back` puts them into the old order. np.argsort(axes) gives the order that undoes `axes`, if they are counted from 0.

## Example

```python
>>> x = Tensor(np.ones((2, 3, 4)))
>>> y = x.transpose(1, 2, 0)
>>> y.shape, y.back(np.ones((3, 4, 2)))[0].shape
((3, 4, 2), (2, 3, 4))
```

## Predict

> For which orders would `axes` itself also undo it?

## Check

```bash
forja test autograd-from-scratch --stage 24
```

Next: `forja stage autograd-from-scratch 25`
