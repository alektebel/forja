# Stage 13: prevent_destroy

**Edit:** `plan.py` → `guard`

## Context

prevent_destroy makes the plan fail when it would destroy a protected resource. It lives in the block, so deleting the block deletes the protection.

## Your task

In plan.py, write guard(steps, config): raise ValueError when a replace step hits a resource whose lifecycle has prevent_destroy. Delete steps are always allowed.

## Example edit

```python
if verb == "replace" and config[address]["lifecycle"]["prevent_destroy"]:
```

## Predict

> You delete the whole block of a protected database. Does prevent_destroy stop the plan?

## Check

```bash
forja test terraform-from-scratch --stage 13
```

Next: `forja stage terraform-from-scratch 14`
