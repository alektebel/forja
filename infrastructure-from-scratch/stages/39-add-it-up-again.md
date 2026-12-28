# Stage 39: Add it up again

**Edit:** `clicks.py` → `total`

## Context

The clicks of one link are now in many rows, and the owner wants one number.

## Your task

Return the sum of the rows (code, 0) to (code, shards - 1). Rows that were never written count as 0.

## Example

```python
>>> total({('a', 0): 3, ('a', 2): 5, ('b', 0): 9}, 'a', shards=4)
8
```

## Predict

> Reading now takes 4 reads instead of 1. Why is that a good trade for a counter?

## Check

```bash
forja test infrastructure-from-scratch --stage 39
```

Next: `forja stage infrastructure-from-scratch 40`
