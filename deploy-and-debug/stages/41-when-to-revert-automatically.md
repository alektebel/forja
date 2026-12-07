# Stage 41: When to revert automatically

**Edit:** `rollout.py` → `rollback_triggers`

## Context

Tie the trigger to the error budget. A short spike is noise; a slow leak eats the month. Between the two thresholds a human is paged and the system does not fight them.

## Your task

In rollout.py, write rollback_triggers(slo, budget_used, window_hours): (should_revert, reason). Compute the burn rate with the SLO's window. Above 14.4 return True; above 6 return False with a reason that says to page; otherwise False.

## Example edit

```python
rate = burn_rate(budget_used, window_hours, slo.window_days)
```

## Predict

> A burn rate of 10.8x: revert automatically, page someone, or ignore?

## Check

```bash
forja test deploy-and-debug --stage 41
```

You finished the course.
