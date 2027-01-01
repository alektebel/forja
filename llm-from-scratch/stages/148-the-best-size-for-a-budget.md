# Stage 148: The best size for a budget

**Edit:** `scaling.py` → `bottom`

## Context

For one budget, small models see much but know little, big ones see little. The loss against log size is a valley: fit a parabola, take its bottom.

## Your task

a, b, c = np.polyfit(np.log(sizes), losses, 2). Return exp(-b / (2a)).

## Example

```python
>>> import math; round(bottom([10, 100, 1000], [1.0, 0.5, 1.0]))
100
```

## Predict

> The smallest size has the lowest loss. Where is the bottom then, and can you trust it?

## Check

```bash
forja test llm-from-scratch --stage 148
```

Next: `forja stage llm-from-scratch 149`
