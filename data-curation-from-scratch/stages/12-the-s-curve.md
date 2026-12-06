# Stage 12: The S-curve

**Edit:** `lsh.py` → `collision_probability`

## Context

Two documents of similarity s collide in a band with probability s**r, and in at least one of b bands with probability 1 - (1 - s**r)**b: an S-curve.

## Your task

In lsh.py, write collision_probability(s, b, r) exactly, with Fractions.

## Example edit

```python
return 1 - (1 - s ** r) ** b
```

## Predict

> What happens to the curve when you increase r and keep b fixed?

## Check

```bash
forja test data-curation-from-scratch --stage 12
```

Next: `forja stage data-curation-from-scratch 13`
