# Stage 37: No giant steps

**Edit:** `train.py` → `clip`

## Context

Now and then one strange example gives a huge gradient that can ruin the model in a single step.

## Your task

Treat all arrays as one long vector. If its length is above limit, multiply every number by the same factor so the length becomes limit. Return new arrays.

## Example

```python
>>> clip([np.array([3.0]), np.array([4.0])], 1.0)
[array([0.6]), array([0.8])]
```

## Predict

> Two arrays, [3] and [4]. What is their length together?

## Check

```bash
forja test llm-from-scratch --stage 37
```

Next: `forja stage llm-from-scratch 38`
