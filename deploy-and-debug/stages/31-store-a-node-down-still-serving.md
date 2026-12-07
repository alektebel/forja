# Stage 31: Store: a node down, still serving

**Edit:** `diagnose.py` → `diagnose_store`

## Context

The quorum is still met, so nothing fails. The sign is the hinted-handoff queue growing while a node is missing.

## Your task

In diagnose_store, after the hot-partition rule: when hint_queue_total is above about 100 and nodes_up < nodes_total, return NODE_DOWN.

## Example edit

```python
if hints > 100 and up < total:
    return Diagnosis(NODE_DOWN, ...)
```

## Predict

> No errors, 5 of 6 nodes up, 420 hints queued. Is anything wrong yet?

## Check

```bash
forja test deploy-and-debug --stage 31
```

Next: `forja stage deploy-and-debug 32`
