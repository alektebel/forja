# Stage 29: Store: too many nodes down

**Edit:** `diagnose.py` → `diagnose_store`

## Context

The same errors with a sane quorum mean the hardware is gone. Same symptom, opposite fix.

## Your task

In diagnose_store, inside the quorum-error rule: every other case returns NODE_DOWN.

## Example edit

```python
return Diagnosis(NODE_DOWN, [f"{down:.0f} of {total:.0f} nodes down", ...], ...)
```

## Predict

> R=2, W=2, N=3 and half the ring is down. Config or hardware?

## Check

```bash
forja test deploy-and-debug --stage 29
```

Next: `forja stage deploy-and-debug 30`
