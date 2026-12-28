# Stage 9: Scores become probabilities

**Edit:** `sampling.py` → `softmax`

## Context

A model gives each token a score (the code calls scores `logits`). Any number is allowed, even a huge or negative one. To choose at random you need positive numbers that sum to 1.

## Your task

Return exp(score) divided by the sum of all exp(score). It must also work for scores around 1000.

## Example

```python
>>> softmax([0.0, 0.0])
[0.5, 0.5]
```

## Predict

> What does Python do with math.exp(1000)?

## Check

```bash
forja test llm-from-scratch --stage 9
```

Next: `forja stage llm-from-scratch 10`
