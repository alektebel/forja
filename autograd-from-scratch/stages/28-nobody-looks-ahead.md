# Stage 28: Nobody looks ahead

**Edit:** `layers.py` → `fill`

## Context

A GPT learns to guess the next character. It must not see it while it learns. So the scores of later places are replaced by a number far below 0, and their chances become 0.

## Your task

Return x with `number` wherever `mask` is True. The mask may have fewer axes than x, and then NumPy stretches it. What was replaced has no influence on the result, so its grad is 0.

## Example

```python
>>> y = fill(Tensor([1, 2, 3]), np.array([False, True, False]), -9)
>>> y.data
array([ 1., -9.,  3.])
>>> y.back(np.ones(3))
(array([1., 0., 1.]),)
```

## Predict

> What would the loss look like if the GPT could see the next character?

## Check

```bash
forja test autograd-from-scratch --stage 28
```

Next: `forja stage autograd-from-scratch 29`
