# Stage 17: Three probes, three questions

**Edit:** `probes.py` → `probe_plan`

## Context

Startup asks whether the container has booted, liveness whether it needs a restart, readiness whether it should get traffic. Confusing liveness with readiness restarts healthy pods.

## Your task

In probes.py, write probe_plan(started, live, ready): (restart, serve). While a startup probe has not passed, nothing else runs. Failed liveness restarts. Failed readiness only stops traffic.

## Example edit

```python
if started is False:
    return (False, False)
```

## Predict

> The database is down and readiness fails. Should the pod restart?

## Check

```bash
forja test kubernetes-from-scratch --stage 17
```

Next: `forja stage kubernetes-from-scratch 18`
