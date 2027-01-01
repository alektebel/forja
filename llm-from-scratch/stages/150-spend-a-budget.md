# Stage 150: Spend a budget

**Edit:** `scaling.py` → `plan`

## Context

With the fit, a budget gives a size, the tokens it can see, and tokens per weight. Chinchilla's is about 20.

## Your task

n = k * budget^p. d = tokens_for(budget, n). Return (n, d, d / n).

## Example

```python
>>> plan(6000, 10, 0.0)
(10.0, 100.0, 10.0)
```

## Predict

> Your fit says 50 tokens per weight. Chinchilla said 20. Who is wrong, or neither?

## Check

```bash
forja test llm-from-scratch --stage 150
```

Next: `forja stage llm-from-scratch 151`
