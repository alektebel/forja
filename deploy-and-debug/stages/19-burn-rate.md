# Stage 19: Burn rate

**Edit:** `metrics.py` → `burn_rate`

## Context

How fast the budget is being spent, relative to a rate that would last the whole window. This is what decides whether to page.

## Your task

In metrics.py, write burn_rate(budget_used_fraction, window_hours, slo_window_days=30): budget used divided by the fraction of the window that has passed.

## Example edit

```python
window_fraction = window_hours / (slo_window_days * 24)
```

## Predict

> 5% of a 30-day budget gone in one hour: what burn rate?

## Check

```bash
forja test deploy-and-debug --stage 19
```

Next: `forja stage deploy-and-debug 20`
