# Stage 33: Read the result of the test

**Edit:** `faults.py` → `Breaker.tested`

## Context

The test comes back. Either the database works again, or it needs more time.

## Your task

The test is over, so self.testing becomes False. If ok, close: self.opened becomes None and self.failures is emptied. If not, start a new pause from `now`.

## Example

```python
>>> b.tested(True, now=9)
>>> b.opened, b.failures
(None, [])
```

## Predict

> You close but keep the old failures. What does the next single failure do?

## Check

```bash
forja test infrastructure-from-scratch --stage 33
```

Next: `forja stage infrastructure-from-scratch 34`
