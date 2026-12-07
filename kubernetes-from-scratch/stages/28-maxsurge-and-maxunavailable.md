# Stage 28: maxSurge and maxUnavailable

**Edit:** `deployment.py` → `surge_and_unavailable`

## Context

Two numbers bound a rolling update: how many extra pods may exist, and how many may be missing. Percentages round in opposite directions.

## Your task

In deployment.py, write surge_and_unavailable(deploy): (surge, unavailable) as counts. Surge rounds up, unavailable rounds down, and if both are 0 unavailable becomes 1. _resolve() is provided.

## Example edit

```python
if surge == 0 and unavailable == 0:
    unavailable = 1
```

## Predict

> With 3 replicas and both set to 25%, how many pods may be unavailable?

## Check

```bash
forja test kubernetes-from-scratch --stage 28
```

Next: `forja stage kubernetes-from-scratch 29`
