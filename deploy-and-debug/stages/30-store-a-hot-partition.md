# Stage 30: Store: a hot partition

**Edit:** `diagnose.py` → `diagnose_store`

## Context

All nodes are up and one takes most of the traffic. More nodes will not help, because the hot key still lands on one of them.

## Your task

In diagnose_store, after the quorum rule: when snapshot.spread("rps") is above about 2.0, return HOT_PARTITION, name the node in the evidence and say in the action that adding nodes will not help.

## Example edit

```python
if snapshot.spread("rps") > 2.0:
```

## Predict

> One node at 675 rps, five at 45. Would a seventh node fix it?

## Check

```bash
forja test deploy-and-debug --stage 30
```

Next: `forja stage deploy-and-debug 31`
