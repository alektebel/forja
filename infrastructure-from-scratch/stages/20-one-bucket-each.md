# Stage 20: One bucket each

**Edit:** `limits.py` → `Limiter.check`

## Context

The bucket works. Now every client needs its own, and nobody tells you beforehand who will come.

## Your task

Find the client's bucket in self.buckets, or make a new one at `now` with self.rate and self.size. If a token can be taken, return 0. Otherwise return how long to wait.

## Example

```python
>>> limiter = Limiter(rate=1, size=1)
>>> limiter.check('ann', 0), limiter.check('ann', 0), limiter.check('bob', 0)
(0, 1.0, 0)
```

## Predict

> Ann has used all her tokens. Does Bob have to wait?

## Check

```bash
forja test infrastructure-from-scratch --stage 20
```

Next: `forja stage infrastructure-from-scratch 21`
