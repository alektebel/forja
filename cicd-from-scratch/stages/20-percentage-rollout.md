# Stage 20: Percentage rollout

**Edit:** `flags.py` → `in_rollout`

## Context

Turning a feature on for 10% and later 20% should keep the first 10% in. Comparing a fixed bucket with a growing threshold does that for free.

## Your task

In flags.py, write in_rollout(key, salt, percent): True when the key's bucket is below percent * 100.

## Example edit

```python
return bucket(key, salt) < percent * 100
```

## Predict

> A user is in at 10%. Are they still in at 20%?

## Check

```bash
forja test cicd-from-scratch --stage 20
```

Next: `forja stage cicd-from-scratch 21`
