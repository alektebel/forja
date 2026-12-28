# Stage 29: Pay for each retry

**Edit:** `faults.py` → `Budget.spend`

## Context

When the database is down for long, everybody tries three times. Three times the traffic is what keeps it down. So retries get a budget, and normal requests fill it.

## Your task

A retry costs 1. If self.saved has at least 1, take 1 away and return True. Otherwise return False and leave it as it is.

## Example

```python
>>> budget = Budget(saved=1.5)
>>> budget.spend(), budget.spend()
(True, False)
```

## Predict

> Each request saves 0.1, and a retry is paid as soon as there is enough. About how many retries can 1000 requests pay for?

## Check

```bash
forja test infrastructure-from-scratch --stage 29
```

Next: `forja stage infrastructure-from-scratch 30`
