# Stage 33: Dispatch on the kind of deployment

**Edit:** `diagnose.py` → `diagnose`

## Context

One entry point for whoever is on call: it looks at what kind of system the snapshot came from.

## Your task

In diagnose.py, write diagnose(snapshot): diagnose_serving for kind "serving", diagnose_store for "store", ValueError for anything else.

## Example edit

```python
if snapshot.kind == "serving":
    return diagnose_serving(snapshot)
```

## Predict

> What should happen for a snapshot of a kind you have no rules for?

## Check

```bash
forja test deploy-and-debug --stage 33
```

Next: `forja stage deploy-and-debug 34`
