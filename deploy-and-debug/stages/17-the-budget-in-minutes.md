# Stage 17: The budget in minutes

**Edit:** `metrics.py` → `SLO.budget_minutes`

## Context

Turned into time, a target becomes something you can argue about: minutes of badness per window.

## Your task

In metrics.py, write the budget_minutes property: window_days x 24 x 60 x allowed_failure_fraction.

## Example edit

```python
return self.window_days * 24 * 60 * self.allowed_failure_fraction
```

## Predict

> 99.9% over 30 days is how many minutes? And 99.99%?

## Check

```bash
forja test deploy-and-debug --stage 17
```

Next: `forja stage deploy-and-debug 18`
