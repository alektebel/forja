# Stage 36: Probe timings for a slow model load

**Edit:** `rollout.py` → `probe_plan`

## Context

The startup probe buys the load time. If its budget is shorter than the load, the container is killed mid-load forever and it looks like a bad image.

## Your task

In rollout.py, write probe_plan(model_load_seconds): a dict with startup, readiness and liveness, each with period_s, failure_threshold and timeout_s. Startup's period x threshold must exceed the load time; readiness must drain in under 30 s.

## Example edit

```python
"failure_threshold": math.ceil(model_load_seconds / 10) + 6
```

## Predict

> The model takes 100 s to load and the startup probe allows 60 s. What do you see?

## Check

```bash
forja test deploy-and-debug --stage 36
```

Next: `forja stage deploy-and-debug 37`
