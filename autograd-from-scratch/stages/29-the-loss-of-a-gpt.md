# Stage 29: The loss of a GPT

**Edit:** `layers.py` → `surprise`

## Context

The model said: the next character is a 3, with chance 0.9. It was a 3, so there is little surprise. With chance 0.01 there would be a lot.

## Your task

`scores` has one row for each guess, and targets[i] is the right choice in row i. Return the average of -log(chance of the right choice), as a Tensor with the shape ().

## Example

```python
>>> surprise(Tensor([[0.0, 0.0], [0.0, 0.0]]), [0, 1]).data.round(4)      # log(2)
np.float64(0.6931)
```

## Predict

> A model knows nothing and has 11 characters to choose from. What is its loss?

## Check

```bash
forja test autograd-from-scratch --stage 29
```

Next: `forja stage autograd-from-scratch 30`
