# Stage 27: Error budget burn rate

**Edit:** `rollout.py` → `burn_rate`

## Context

An SLO of 99.9% allows 0.1% errors. The burn rate says how many times faster than allowed you are spending that budget.

## Your task

In rollout.py, write burn_rate(slo, errors, total): Fraction(errors, total) / (1 - slo), and 0 when there were no requests.

## Example edit

```python
return Fraction(errors, total) / (1 - slo)
```

## Predict

> SLO 99.9% and 1.44% errors. What is the burn rate?

## Check

```bash
forja test cicd-from-scratch --stage 27
```

Next: `forja stage cicd-from-scratch 28`
