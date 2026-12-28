# Stage 17: Multiply arrays

**Edit:** `tensor.py` → `Tensor.__mul__`

## Context

Number by number, not yet the matrix product. The rule is the one from Value: the slope for one is the other one.

## Your task

Return the product as a Tensor. `back` returns grad * other for self, and grad * self for other, each with the right shape.

## Example

```python
>>> a, b = Tensor([[1, 2], [3, 4]]), Tensor([10, 20])
>>> (a * b).back(np.ones((2, 2)))[1]
array([4., 6.])
```

## Predict

> Why must you shrink after the multiplication and not before?

## Check

```bash
forja test autograd-from-scratch --stage 17
```

Next: `forja stage autograd-from-scratch 18`
