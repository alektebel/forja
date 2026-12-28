# Stage 21: A weighted average

**Edit:** `attention.py` → `mix`

## Context

Each token also has a value, the numbers it hands over when others look at it. Once a token knows how much to look at each one, it collects their values in that proportion.

## Your task

Return the sum of all value rows, each multiplied by its weight.

## Example

```python
>>> mix([0.5, 0.5], [[4.0, 0.0], [0.0, 2.0]])
[2.0, 1.0]
```

## Predict

> Weights are [0.25, 0.75] and the rows are [4, 0] and [0, 4]. What comes out?

## Check

```bash
forja test llm-from-scratch --stage 21
```

Next: `forja stage llm-from-scratch 22`
