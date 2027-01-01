# Stage 151: What is still to come

**Edit:** `decision.py` → `returns_to_go`

## Context

The Decision Transformer (Chen et al. 2021) learns acting as next-token prediction. Each step is labelled with the return from there to the end.

## Your task

Return, for each step, the sum of the rewards from it to the end.

## Example

```python
>>> returns_to_go([-1, -1, -1])
[-3, -2, -1]
```

## Predict

> Why the return still to come, and not the reward of the step?

## Check

```bash
forja test llm-from-scratch --stage 151
```

Next: `forja stage llm-from-scratch 152`
