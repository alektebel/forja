# Stage 19: e to the power

**Edit:** `tensor.py` → `Tensor.exp`

## Context

A GPT turns scores into chances with e ** x. This function is its own slope.

## Your task

Return e ** x for each number. The slope is the result itself. np.exp calculates it.

## Example

```python
>>> x = Tensor([0.0])
>>> x.exp().back(np.array([5.0]))
(array([5.]),)
```

## Predict

> Where else did a slope use the result instead of the input?

## Check

```bash
forja test autograd-from-scratch --stage 19
```

Next: `forja stage autograd-from-scratch 20`
