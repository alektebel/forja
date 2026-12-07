# Stage 37: Compare a canary with the baseline

**Edit:** `rollout.py` → `compare_versions`

## Context

A canary is judged against the version running beside it, on the tail and on the error rate, with the sample count kept next to them.

## Your task

In rollout.py, write compare_versions: baseline_p99, canary_p99, p99_ratio, baseline_error_rate, canary_error_rate, error_rate_delta and canary_samples. Error rates are errors over latencies plus errors. No traffic must not divide by zero.

## Example edit

```python
canary_rate = canary_errors / max(len(canary_latencies) + canary_errors, 1)
```

## Predict

> 980 successes and 20 errors: is the error rate 20/980 or 20/1000?

## Check

```bash
forja test deploy-and-debug --stage 37
```

Next: `forja stage deploy-and-debug 38`
