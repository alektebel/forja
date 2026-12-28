# Stage 31: Notice that it is broken

**Edit:** `faults.py` → `Breaker.failed`

## Context

Many failures in a short time mean trouble, so stop calling. Then nobody waits for nothing, and the database gets time to recover. The circuit breaker at home does the same.

## Your task

Add `now` to self.failures and drop the times that are self.window seconds old or older. If at least self.limit are left, set self.opened to now.

## Not in this stage

- This counts failures and not their share. A very busy service would compare them with the successes.

## Example

```python
>>> b = Breaker(limit=2, window=10)
>>> b.failed(0); b.failed(3)
>>> b.opened
3
```

## Predict

> The limit is 5 in 10 seconds. There is one failure per minute, all day. Does it open?

## Check

```bash
forja test infrastructure-from-scratch --stage 31
```

Next: `forja stage infrastructure-from-scratch 32`
