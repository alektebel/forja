# Stage 7: How many nodes can fail

**Edit:** `capacity.py` → `tolerable_failures`

## Context

The number to put in an availability review: how many replicas can be down before reads or writes stop.

## Your task

In capacity.py, write tolerable_failures: {"reads": n - r, "writes": n - w, "either": the smaller}, each at least 0.

## Example edit

```python
"either": max(0, min(n - r, n - w))
```

## Predict

> N=3, R=2, W=2. One failure or two?

## Check

```bash
forja test deploy-and-debug --stage 7
```

Next: `forja stage deploy-and-debug 8`
