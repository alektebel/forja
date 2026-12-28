# Stage 18: A power, for each number

**Edit:** `tensor.py` → `Tensor.__pow__`

## Context

Division, roots and squares of whole arrays: one rule for all.

## Your task

Return self ** n, where n is a plain number. `back` returns a tuple with one part: grad times the slope n * x ** (n - 1).

## Example

```python
>>> x = Tensor([1, 2, 3])
>>> (x ** 2).back(np.ones(3))
(array([2., 4., 6.]),)
```

## Predict

> The square root is x ** 0.5. What is its slope at 0?

## Check

```bash
forja test autograd-from-scratch --stage 18
```

Next: `forja stage autograd-from-scratch 19`
