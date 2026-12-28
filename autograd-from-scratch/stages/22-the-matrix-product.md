# Stage 22: The matrix product

**Edit:** `tensor.py` → `Tensor.__matmul__`

## Context

This is where a GPT spends almost all its time. The rule for the way back looks like a trick, but the shapes help you to find it.

## Your task

Return self @ other. The grad for self is grad @ (other, turned), and the grad for other is (self, turned) @ grad. Turned means: the last two axes are exchanged. Both have at least 2 axes. There can be more in front, and NumPy may stretch them, so shrink both. `other` may be an array.

## Example

```python
>>> a, b = Tensor(np.ones((2, 3))), Tensor(np.ones((3, 4)))
>>> [g.shape for g in (a @ b).back(np.ones((2, 4)))]
[(2, 3), (3, 4)]
```

## Predict

> self is 2 x 3, other is 3 x 4. What shape has grad, and which products give 2 x 3?

## Check

```bash
forja test autograd-from-scratch --stage 22
```

Next: `forja stage autograd-from-scratch 23`
