# Stage 139: The penalty

**Edit:** `positions.py` → `alibi`

## Context

Each score of a query i on a key j before it is lowered by slope times i - j. The future is masked anyway: 0 there.

## Your task

Return the (heads, T, T) array -slope[h] * max(i - j, 0).

## Example

```python
>>> alibi(1, 3).tolist()
[[[-0.0, -0.0, -0.0], [-0.00390625, -0.0, -0.0], [-0.0078125, -0.00390625, -0.0]]]
```

## Predict

> Nothing here depends on how long the training texts were. What happens at twice the length?

## Check

```bash
forja test llm-from-scratch --stage 139
```

Next: `forja stage llm-from-scratch 140`
