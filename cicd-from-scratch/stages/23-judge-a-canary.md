# Stage 23: Judge a canary

**Edit:** `rollout.py` → `canary_verdict`

## Context

The canary and the baseline serve the same minutes of traffic. Compare them with each other, wait when there is too little data, and roll back when the canary is clearly worse.

## Your task

In rollout.py, write canary_verdict(baseline, canary, policy): "wait" below min_requests; "rollback" when the error rate exceeds the baseline's by more than error_margin or the p99 exceeds latency_factor times the baseline's; else "promote".

## Example edit

```python
if rate(canary) > rate(baseline) + policy["error_margin"]:
    return "rollback"
```

## Predict

> The whole site is at 5% errors and the canary is at 5.5%. Roll back?

## Check

```bash
forja test cicd-from-scratch --stage 23
```

Next: `forja stage cicd-from-scratch 24`
