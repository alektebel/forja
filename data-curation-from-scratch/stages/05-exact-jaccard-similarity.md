# Stage 5: Exact Jaccard similarity

**Edit:** `shingles.py` → `jaccard`

## Context

Jaccard similarity is the size of the intersection over the size of the union. It is the quantity MinHash will estimate, so compute it exactly first.

## Your task

In shingles.py, write jaccard(a, b) returning a Fraction. Two empty sets are identical: return 1.

## Example edit

```python
return Fraction(len(a & b), len(a | b))
```

## Predict

> What is the Jaccard similarity of two empty sets, and why not divide by zero?

## Check

```bash
forja test data-curation-from-scratch --stage 5
```

Next: `forja stage data-curation-from-scratch 6`
