# Stage 146: What the budget pays

**Edit:** `scaling.py` → `tokens_for`

## Context

With a fixed budget, a bigger model sees fewer tokens.

## Your task

Return budget / (6 * n).

## Example

```python
>>> tokens_for(6000, 10)
100.0
```

## Predict

> Twice the weights: how many tokens?

## Check

```bash
forja test llm-from-scratch --stage 146
```

Next: `forja stage llm-from-scratch 147`
