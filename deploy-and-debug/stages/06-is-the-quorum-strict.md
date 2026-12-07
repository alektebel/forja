# Stage 6: Is the quorum strict?

**Edit:** `capacity.py` → `quorum_is_strict`

## Context

A read is guaranteed to see the latest write only when every read set overlaps every write set.

## Your task

In capacity.py, write quorum_is_strict: R + W > N.

## Example edit

```python
return r + w > n
```

## Predict

> N=3, R=1, W=2. Can a read miss the latest write?

## Check

```bash
forja test deploy-and-debug --stage 6
```

Next: `forja stage deploy-and-debug 7`
