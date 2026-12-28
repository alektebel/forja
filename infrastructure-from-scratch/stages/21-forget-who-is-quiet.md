# Stage 21: Forget who is quiet

**Edit:** `limits.py` → `Limiter.forget`

## Context

A million clients came once and never again. Each left a bucket in memory.

## Your task

Remove from self.buckets every bucket that is full at `now`. Keep the others as they are.

## Example

```python
>>> limiter.check('ann', 0)
0
>>> limiter.forget(3600)
>>> limiter.buckets
{}
```

## Predict

> Why is it safe to forget a full bucket, but not a half empty one?

## Check

```bash
forja test infrastructure-from-scratch --stage 21
```

Next: `forja stage infrastructure-from-scratch 22`
