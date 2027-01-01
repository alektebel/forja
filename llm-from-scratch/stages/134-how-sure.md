# Stage 134: How sure?

**Edit:** `looped.py` → `confidence`

## Context

To stop early, the model must say when it is sure: the probability of its best token.

## Your task

logits is an array (..., V). Return the softmax probability of the best token: 1 / the sum of e^(logits - max).

## Example

```python
>>> confidence(np.array([[0.0, 0.0], [9.0, 0.0]])).round(3).tolist()
[0.5, 1.0]
```

## Predict

> Why is 1 / sum of e^(l - max) the best token's probability?

## Check

```bash
forja test llm-from-scratch --stage 134
```

Next: `forja stage llm-from-scratch 135`
