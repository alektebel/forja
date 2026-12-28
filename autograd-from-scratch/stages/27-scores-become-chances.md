# Stage 27: Scores become chances

**Edit:** `layers.py` → `log_softmax`

## Context

A GPT gives each character a score. e ** score, divided by the sum of all of them, is its chance. The loss needs the logarithm of that. e ** 1000 is too large for a normal number, so do both in one operation.

## Your task

For each row along the last axis, return the logarithm of the chances: x - log(sum of e ** x). First subtract the largest x of the row: the result is the same. The grad is grad - chances * (sum of grad along the last axis).

## Example

```python
>>> log_softmax(Tensor([[0.0, 0.0]])).data.round(4)
array([[-0.6931, -0.6931]])
>>> log_softmax(Tensor([[1000.0, 0.0]])).data
array([[    0., -1000.]])
```

## Predict

> Why does the result stay the same if you subtract the same number from all scores?

## Check

```bash
forja test autograd-from-scratch --stage 27
```

Next: `forja stage autograd-from-scratch 28`
