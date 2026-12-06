# Stage 19: Flag training text that leaks the eval set

**Edit:** `contamination.py` → `contaminated`

## Context

Index every eval n-gram, then scan the training set once. A document that shares any n-gram with an eval item is flagged.

## Your task

In contamination.py, write contaminated(train, evals, n): {train id: sorted eval ids it overlaps}, flagged documents only.

## Example edit

```python
hits |= index.get(gram, set())
```

## Predict

> Is a 7-word overlap enough to flag with n = 8?

## Check

```bash
forja test data-curation-from-scratch --stage 19
```

Next: `forja stage data-curation-from-scratch 20`
