# Stage 15: Add arrays

**Edit:** `tensor.py` → `Tensor.__add__`

## Context

Between two arrays there are too many slopes to write down. So a result remembers a function: give it the grad of the result, and it returns the grads of the inputs.

## Your task

Return Tensor(sum, inputs, back). `back` takes the grad of the result and returns a tuple with one grad for self and one for other. Each must have the shape of its input, so use shrink. `other` may be an array or a number.

## Example

```python
>>> a, b = Tensor(np.ones((3, 2))), Tensor([1, 2])
>>> c = a + b
>>> c.back(np.ones((3, 2)))[1]
array([3., 3.])
```

## Predict

> If nothing was stretched, what does back return for an addition?

## Check

```bash
forja test autograd-from-scratch --stage 15
```

Next: `forja stage autograd-from-scratch 16`
