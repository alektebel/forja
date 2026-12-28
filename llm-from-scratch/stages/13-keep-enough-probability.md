# Stage 13: Keep enough probability

**Edit:** `sampling.py` → `top_p`

## Context

A fixed k is too many when the model is sure and too few when it is not. Top-p keeps as many tokens as it takes to cover a share of the probability.

## Your task

Go from most to least likely (on a tie, smaller index first) and keep tokens until their probabilities add up to at least p. Return a new list with their scores, and DROPPED for the rest.

## Example

```python
>>> top_p([3.0, 0.0], 0.5)
[3.0, -inf]
```

## Predict

> Probabilities are 0.5, 0.3, 0.15 and 0.05, and p is 0.9. How many stay?

## Check

```bash
forja test llm-from-scratch --stage 13
```

Next: `forja stage llm-from-scratch 14`
