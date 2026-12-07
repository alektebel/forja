# Stage 31: The gate before a merge or deploy

**Edit:** `release.py` → `gate`

## Context

Branch protection is a small rule with one trap: a required check that never reported is not a pass.

## Your task

In release.py, write gate(required, statuses): "blocked" when a required check failed, else "pending" when one is pending or absent, else "ready".

## Example edit

```python
seen = [statuses.get(name, "pending") for name in required]
```

## Predict

> The required test job never started. Can the change merge?

## Check

```bash
forja test cicd-from-scratch --stage 31
```

Next: `forja stage cicd-from-scratch 32`
