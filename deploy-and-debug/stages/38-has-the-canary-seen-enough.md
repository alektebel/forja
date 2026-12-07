# Stage 38: Has the canary seen enough?

**Edit:** `rollout.py` → `enough_samples`

## Context

To see a change in a rare event you need many samples. A canary with clean metrics and 90 requests has proved nothing.

## Your task

In rollout.py, write enough_samples(canary_samples, baseline_rate, detectable_increase=2.0): samples >= 10 / baseline_rate / detectable_increase. Treat a baseline rate of 0 or less as 0.001.

## Example edit

```python
return canary_samples >= 10 / baseline_rate / detectable_increase
```

## Predict

> At a 0.1% error rate, how many requests before a doubling is visible?

## Check

```bash
forja test deploy-and-debug --stage 38
```

Next: `forja stage deploy-and-debug 39`
