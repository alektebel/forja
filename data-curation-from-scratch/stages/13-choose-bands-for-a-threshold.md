# Stage 13: Choose bands for a threshold

**Edit:** `lsh.py` → `choose_bands`

## Context

You choose b and r with b * r = n so that the steep part of the S-curve sits at your similarity threshold.

## Your task

In lsh.py, write choose_bands(n, threshold): the (b, r) dividing n whose collision probability at the threshold is nearest 1/2; ties to the smaller b.

## Example edit

```python
gap = abs(collision_probability(threshold, b, r) - Fraction(1, 2))
```

## Predict

> For n = 64 and a threshold of 0.7, which split do you expect?

## Check

```bash
forja test data-curation-from-scratch --stage 13
```

Next: `forja stage data-curation-from-scratch 14`
