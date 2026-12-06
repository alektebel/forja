# Stage 25: Cap how often a small domain repeats

**Edit:** `mixture.py` → `cap_epochs`

## Context

Repeating a small domain too many times makes the model memorize it. Cap each domain at available * max_epochs and give the excess to the others.

## Your task

In mixture.py, write cap_epochs(weights, available, budget, max_epochs): fix capped domains at their cap, re-allocate the rest, repeat. ValueError when caps total less than the budget.

## Example edit

```python
fixed[d] = caps[d]
```

## Predict

> If one domain is capped, does the total still equal the budget?

## Check

```bash
forja test data-curation-from-scratch --stage 25
```

Next: `forja stage data-curation-from-scratch 26`
