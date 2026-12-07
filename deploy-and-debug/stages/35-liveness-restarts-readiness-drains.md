# Stage 35: Liveness restarts, readiness drains

**Edit:** `rollout.py` → `HealthCheck.record`

## Context

Failures must be consecutive, or a flaky network restarts the fleet. At the threshold liveness restarts the container and every other probe only removes it from the load balancer.

## Your task

In rollout.py, write HealthCheck.record(healthy): a healthy result resets the counter and returns "none". A failure adds one; below the threshold return "none", otherwise "restart" for liveness and "remove_from_lb" for the rest.

## Example edit

```python
return "restart" if self.kind == "liveness" else "remove_from_lb"
```

## Predict

> A replica with a full KV cache fails its readiness probe. Should it be restarted?

## Check

```bash
forja test deploy-and-debug --stage 35
```

Next: `forja stage deploy-and-debug 36`
