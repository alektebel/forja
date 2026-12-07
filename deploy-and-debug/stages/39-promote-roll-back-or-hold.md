# Stage 39: Promote, roll back or hold

**Edit:** `rollout.py` → `canary_verdict`

## Context

Hold is a real answer, and the one most often missing. Without enough traffic neither promoting nor rolling back is justified.

## Your task

In rollout.py, write canary_verdict(comparison, p99_tolerance, error_tolerance): (verdict, reason). In order: not enough samples is "hold"; error_rate_delta above its tolerance is "rollback"; p99_ratio above its tolerance is "rollback"; otherwise "promote".

## Example edit

```python
if not enough_samples(comparison["canary_samples"], comparison["baseline_error_rate"]):
    return "hold", ...
```

## Predict

> A canary is 3x slower after 90 requests. Roll back?

## Check

```bash
forja test deploy-and-debug --stage 39
```

Next: `forja stage deploy-and-debug 40`
