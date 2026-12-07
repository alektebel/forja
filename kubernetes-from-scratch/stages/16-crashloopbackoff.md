# Stage 16: CrashLoopBackOff

**Edit:** `probes.py` → `backoff`

## Context

A container that keeps crashing is restarted with a growing delay, so a broken pod does not burn a node. That delay is what CrashLoopBackOff means.

## Your task

In probes.py, write backoff(crashes, last_run_seconds): 10 seconds for the first crash, doubling each consecutive crash, capped at 300. A container that ran 600 seconds or more is back to 10.

## Example edit

```python
return min(10 * 2 ** (crashes - 1), 300)
```

## Predict

> How long is the wait after the sixth crash in a row?

## Check

```bash
forja test kubernetes-from-scratch --stage 16
```

Next: `forja stage kubernetes-from-scratch 17`
