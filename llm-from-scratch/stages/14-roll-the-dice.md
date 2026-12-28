# Stage 14: Roll the dice

**Edit:** `sampling.py` → `draw`

## Context

Lay the probabilities end to end and they fill the line from 0 to 1. A random number lands in exactly one slice.

## Your task

Return the token whose slice contains r. A slice includes its left edge and not its right edge. If rounding leaves r past the end, return the last token with a probability above 0.

## Example

```python
>>> draw([0.25, 0.75], 0.5)
1
```

## Predict

> Probabilities are [0.25, 0.75] and r is exactly 0.25. Which token?

## Check

```bash
forja test llm-from-scratch --stage 14
```

Next: `forja stage llm-from-scratch 15`
