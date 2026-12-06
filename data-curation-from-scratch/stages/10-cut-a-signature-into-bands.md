# Stage 10: Cut a signature into bands

**Edit:** `lsh.py` → `bands`

## Context

Comparing every pair is quadratic. LSH cuts each signature into b bands of r rows and only compares documents that match on a whole band.

## Your task

In lsh.py, write bands(sig, b): b tuples of r = len(sig) // b consecutive rows. Raise ValueError if b does not divide the length.

## Example edit

```python
[tuple(sig[i * r:(i + 1) * r]) for i in range(b)]
```

## Predict

> What would silently happen to the last rows if b did not divide n?

## Check

```bash
forja test data-curation-from-scratch --stage 10
```

Next: `forja stage data-curation-from-scratch 11`
