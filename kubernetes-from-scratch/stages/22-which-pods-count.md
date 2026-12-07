# Stage 22: Which pods count?

**Edit:** `replicaset.py` → `active`

## Context

A pod that has finished or is being deleted will not serve again. Counting it would leave the application one short.

## Your task

In replicaset.py, write active(pods): the pods whose phase is not Succeeded or Failed and that are not deleting, in the order given.

## Example edit

```python
if item["phase"] not in ("Succeeded", "Failed") and not item["deleting"]
```

## Predict

> Does a Pending pod count toward the replica total?

## Check

```bash
forja test kubernetes-from-scratch --stage 22
```

Next: `forja stage kubernetes-from-scratch 23`
