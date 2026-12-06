# Stage 27: Check one reasoning step

**Edit:** `verifier.py` → `check_step`

## Context

A step like '3 * (4 + 1) = 15' is checkable: both sides must evaluate to the same exact value.

## Your task

In verifier.py, write check_step(step): True or False, and ValueError unless there is exactly one '='.

## Example edit

```python
return evaluate(lhs) == evaluate(rhs)
```

## Predict

> Is '1 / 3 + 1 / 3 = 2 / 3' true with exact arithmetic?

## Check

```bash
forja test data-curation-from-scratch --stage 27
```

Next: `forja stage data-curation-from-scratch 28`
