# Stage 28: Health checks

**Edit:** `runtime.py` → `health_status`

## Context

A running process is not a working one. A health check asks the container itself, with a start period so that a slow boot is not counted as a failure.

## Your task

In runtime.py, write health_status(results, start_period, interval, retries): "starting", "healthy" or "unhealthy". Any success is healthy; failures while still starting and inside the start period do not count; `retries` consecutive counted failures are unhealthy.

## Example edit

```python
if status == "starting" and (index + 1) * interval <= start_period:
    continue
```

## Predict

> The app takes 25 s to boot and checks run every 10 s. What stops it being marked unhealthy?

## Check

```bash
forja test docker-from-scratch --stage 28
```

Next: `forja stage docker-from-scratch 29`
