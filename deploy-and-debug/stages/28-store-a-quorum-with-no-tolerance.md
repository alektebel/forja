# Stage 28: Store: a quorum with no tolerance

**Edit:** `diagnose.py` → `diagnose_store`

## Context

Requests fail with one node down. If R + W > N + 1, the configuration never tolerated a failure, and the fix is a config value.

## Your task

In diagnose_store, after the partition rule: when the read or write error rate is above about 0.05, and r + w > n + 1, and at most n - 1 nodes are down, return QUORUM_TOO_STRICT.

## Example edit

```python
if r + w > n + 1 and down <= n - 1:
    return Diagnosis(QUORUM_TOO_STRICT, ...)
```

## Predict

> N=3, R=3, W=3 and one node down. What fails?

## Check

```bash
forja test deploy-and-debug --stage 28
```

Next: `forja stage deploy-and-debug 29`
