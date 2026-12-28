# Stage 30: Try again, but not for ever

**Edit:** `faults.py` → `retry`

## Context

Now put both together. Another try helps if the other side was away for a moment. It does not help if the request itself is wrong.

## Your task

Return await work(). If it raises Unavailable, pay one retry from the budget, wait backoff(attempt, rng.random()) with sim.sleep, and try again. Try at most `attempts` times. If you may not try again, let the last error through. Other errors go straight to the caller. Do not call budget.earn(): the service does.

## Example

```python
>>> link = await retry(sim, read, 3, budget, rng)
```

## Predict

> The third of three attempts fails. How long do you wait after it?

## Check

```bash
forja test infrastructure-from-scratch --stage 30
```

Next: `forja stage infrastructure-from-scratch 31`
