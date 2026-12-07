# Stage 19: A stable bucket per user

**Edit:** `flags.py` → `bucket`

## Context

A percentage rollout needs a number for each user that never changes. Hash the user id with a salt, and never use Python's hash(), which differs per process.

## Your task

In flags.py, write bucket(key, salt): sha256 of salt + ":" + key, first 8 hex digits as an integer, modulo 10000.

## Example edit

```python
int(hashlib.sha256(text).hexdigest()[:8], 16) % 10000
```

## Predict

> Why would hash(user_id) % 100 break a rollout?

## Check

```bash
forja test cicd-from-scratch --stage 19
```

Next: `forja stage cicd-from-scratch 20`
