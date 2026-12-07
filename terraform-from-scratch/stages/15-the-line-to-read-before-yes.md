# Stage 15: The line to read before yes

**Edit:** `plan.py` → `summary`

## Context

Plan: 1 to add, 0 to change, 1 to destroy. That last number is the one that matters, and a replace counts in it.

## Your task

In plan.py, write summary(steps): "Plan: A to add, C to change, D to destroy." where a replace counts as one add and one destroy, or "No changes." for an empty plan.

## Example edit

```python
destroy = sum(1 for verb, _ in steps if verb in ("delete", "replace"))
```

## Predict

> A plan with a single replace: how many to destroy?

## Check

```bash
forja test terraform-from-scratch --stage 15
```

Next: `forja stage terraform-from-scratch 16`
