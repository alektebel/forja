# Stage 23: Another shape

**Edit:** `tensor.py` → `Tensor.reshape`

## Context

The numbers stay in their order, only the borders move. A GPT does it to compare all places of all rows at once.

## Your task

Return the same numbers in the new shape. `back` gives grad the old shape again.

## Example

```python
>>> x = Tensor(np.arange(6)).reshape(2, 3)
>>> x.back(np.ones((2, 3)))[0].shape
(6,)
```

## Predict

> Why is there nothing to multiply?

## Check

```bash
forja test autograd-from-scratch --stage 23
```

Next: `forja stage autograd-from-scratch 24`
