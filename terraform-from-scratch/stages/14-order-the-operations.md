# Stage 14: Order the operations

**Edit:** `plan.py` → `sequence`

## Context

A replace is a delete and a create. By default the delete comes first; create_before_destroy makes the new one first and removes the old one at the very end.

## Your task

In plan.py, write sequence(steps, config, state): up-front deletes in delete_order, then creates and updates in plan order (create-replacement for create_before_destroy), then delete-deposed in delete_order.

## Example edit

```python
ops.append(("create-replacement", address))
late.append(address)
```

## Predict

> A DNS record points at an instance you are replacing. Which order keeps the site up?

## Check

```bash
forja test terraform-from-scratch --stage 14
```

Next: `forja stage terraform-from-scratch 15`
