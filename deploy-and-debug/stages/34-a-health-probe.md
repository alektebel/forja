# Stage 34: A health probe

**Edit:** `rollout.py` → `HealthCheck.__init__`

## Context

Liveness, readiness and startup are different questions asked the same way. A probe starts with no failures counted.

## Your task

In rollout.py, write HealthCheck.__init__: store name, kind, timeout_s and failure_threshold, set consecutive_failures to 0, and raise ValueError unless kind is liveness, readiness or startup.

## Example edit

```python
if kind not in ("liveness", "readiness", "startup"):
    raise ValueError(...)
```

## Predict

> A model server loading weights for two minutes: alive? ready?

## Check

```bash
forja test deploy-and-debug --stage 34
```

Next: `forja stage deploy-and-debug 35`
