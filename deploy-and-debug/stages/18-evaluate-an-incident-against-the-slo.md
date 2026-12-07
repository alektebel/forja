# Stage 18: Evaluate an incident against the SLO

**Edit:** `metrics.py` → `SLO.evaluate`

## Context

Count the bad events, then express them as a share of the budget. Errors are bad events and they are requests too.

## Your task

In metrics.py, write SLO.evaluate(latencies_ms, errors): bad = latencies over the threshold plus errors; total = latencies plus errors. Return compliance, bad_events, budget_used and met. With no traffic: compliance 1.0, budget_used 0.0, met True.

## Example edit

```python
budget_used = (bad / total) / self.allowed_failure_fraction
```

## Predict

> 1 bad request in 1000 at a 99.9% target uses how much of the budget?

## Check

```bash
forja test deploy-and-debug --stage 18
```

Next: `forja stage deploy-and-debug 19`
