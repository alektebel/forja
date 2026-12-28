# Stage 32: Test with one request

**Edit:** `faults.py` → `Breaker.allow`

## Context

The breaker is open and nothing passes. But how will you know that the database is back? Somebody has to try, and one is enough.

## Your task

Closed (self.opened is None): return True. Open: return False until self.pause seconds have passed. After that let one request through as a test: set self.testing to True and return True. While the test is out, return False.

## Example

```python
>>> b.opened, b.pause
(3, 5)
>>> b.allow(7), b.allow(8), b.allow(8)
(False, True, False)
```

## Predict

> The pause is over and 1000 requests arrive in the same second. How many reach the database?

## Check

```bash
forja test infrastructure-from-scratch --stage 32
```

Next: `forja stage infrastructure-from-scratch 33`
