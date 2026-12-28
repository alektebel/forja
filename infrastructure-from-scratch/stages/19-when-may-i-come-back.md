# Stage 19: When may I come back?

**Edit:** `limits.py` → `Bucket.wait`

## Context

A client that only hears no will ask again at once. Tell it how long to wait, and most will.

## Your task

Return the seconds until there is one whole token, or 0 if there is one now. This is only a question: it must not change the bucket.

## Not in this stage

- Computers round. A client that comes back at exactly this moment may be told to wait a tiny bit more.

## Example

```python
>>> bucket.tokens, bucket.last, bucket.rate
(0.5, 0, 0.25)
>>> bucket.wait(0)
2.0
```

## Predict

> There are 0.5 tokens and the rate is 2 per second. How long?

## Check

```bash
forja test infrastructure-from-scratch --stage 19
```

Next: `forja stage infrastructure-from-scratch 20`
