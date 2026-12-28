# Stage 18: Pay with a token

**Edit:** `limits.py` → `Bucket.take`

## Context

Nobody has to add tokens every second. It is enough to work out how many there would be when somebody asks.

## Your task

Bring self.tokens up to date with refill and set self.last to now. If there is at least one whole token, take one and return True. Otherwise return False.

## Example

```python
>>> bucket = Bucket(rate=1, size=2, now=0)
>>> [bucket.take(0), bucket.take(0), bucket.take(0)]
[True, True, False]
```

## Predict

> The rate is 1 per second, and a client asks every 0.5 seconds. If you only update self.last when a request passes, what goes wrong?

## Check

```bash
forja test infrastructure-from-scratch --stage 18
```

Next: `forja stage infrastructure-from-scratch 19`
