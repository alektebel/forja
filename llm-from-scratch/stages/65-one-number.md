# Stage 65: One number

**Edit:** `judge.py` → `grade`

## Context

The judge has one weight for each feature. Good features have weights above 0, bad ones below. A sigmoid turns the mean into a number between 0 and 1.

## Your task

Return 1 / (1 + exp(-mean)), where mean is the mean weight of the features in `found`. A feature without a weight counts as 0. No features: the mean is 0.

## Example

```python
>>> grade({"good": 4.0}, ["good", "day"])
0.8807970779778823
```

## Predict

> A very long page has many unknown words. What happens to its grade?

## Check

```bash
forja test llm-from-scratch --stage 65
```

Next: `forja stage llm-from-scratch 66`
