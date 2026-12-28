# Stage 10: Take the best token

**Edit:** `sampling.py` → `greedy`

## Context

The simplest way to choose: always take the highest score.

## Your task

Return the index of the largest score. On a tie return the smallest index.

## Example

```python
>>> greedy([-5.0, -1.0, -3.0])
1
```

## Predict

> Which index comes out of [1.0, 7.0, 7.0]?

## Check

```bash
forja test llm-from-scratch --stage 10
```

Next: `forja stage llm-from-scratch 11`
