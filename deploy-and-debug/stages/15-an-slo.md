# Stage 15: An SLO

**Edit:** `metrics.py` → `SLO.__init__`

## Context

An objective is a threshold, a target fraction and a window. A target of 0 or 1 is not an objective.

## Your task

In metrics.py, write SLO.__init__: store name, threshold_ms, target and window_days. ValueError unless 0 < target < 1.

## Example edit

```python
if not 0 < target < 1:
    raise ValueError(...)
```

## Predict

> Why is a target of exactly 1.0 refused?

## Check

```bash
forja test deploy-and-debug --stage 15
```

Next: `forja stage deploy-and-debug 16`
