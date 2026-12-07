# Stage 32: Store: healthy

**Edit:** `diagnose.py` → `diagnose_store`

## Context

When no rule fires, the store is healthy and the diagnosis shows the numbers.

## Your task

Finish diagnose_store: replace the final raise with a Diagnosis of cause HEALTHY, evidence and the action "none". All five store faults must now be identified.

## Example edit

```python
return Diagnosis(HEALTHY, [f"{up:.0f}/{total:.0f} nodes up, no quorum errors"], "none")
```

## Predict

> Hints are queued but every node is up. Is a node down?

## Check

```bash
forja test deploy-and-debug --stage 32
```

Next: `forja stage deploy-and-debug 33`
