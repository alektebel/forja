# Stage 9: Estimate Jaccard from two signatures

**Edit:** `minhash.py` → `estimate`

## Context

The fraction of positions where two signatures agree estimates Jaccard. More permutations means less error, at the cost of a longer signature.

## Your task

In minhash.py, write estimate(sig_a, sig_b) as a Fraction. Raise ValueError if the signatures are empty or differ in length.

## Example edit

```python
Fraction(sum(1 for x, y in zip(sig_a, sig_b) if x == y), len(sig_a))
```

## Predict

> With 256 permutations, roughly how far off can the estimate be?

## Check

```bash
forja test data-curation-from-scratch --stage 9
```

Next: `forja stage data-curation-from-scratch 10`
