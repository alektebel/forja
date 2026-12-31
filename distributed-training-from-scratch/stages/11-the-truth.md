# Stage 11: The truth

**Edit:** `one.py` → `gradients`

## Context

cross_entropy says how wrong the scores are, and gives the first gradient. With this function, one machine knows the right answer. Everything that you build after it must give the same numbers.

## Your task

Return the loss, and the gradients of all layers. cross_entropy(scores, y) returns the loss and the gradient of the scores.

## Example

```python
>>> layers, params = small(); x, y = examples(4, 6)
>>> loss, grads = Cluster(1).run(gradients, layers, params, x, y)[0]
>>> round(loss, 2), grads[0]["table"].shape
(3.73, (21, 8))
```

## Predict

> A cluster computes gradients that are a little wrong. Would you see it in the loss?

## Check

```bash
forja test distributed-training-from-scratch --stage 11
```

Next: `forja stage distributed-training-from-scratch 12`
