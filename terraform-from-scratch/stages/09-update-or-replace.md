# Stage 9: Update or replace?

**Edit:** `plan.py` → `action`

## Context

Some attributes can be edited on a live resource. Others cannot, and changing one means destroying the resource and making a new one.

## Your task

In plan.py, write action(schema, prior, desired): "create" when prior is None, "noop" with no change, "replace" when a changed attribute is in force_new, else "update".

## Example edit

```python
if any(name in schema["force_new"] for name in names):
    return "replace"
```

## Predict

> You change an instance's image and its size in one edit. Update or replace?

## Check

```bash
forja test terraform-from-scratch --stage 9
```

Next: `forja stage terraform-from-scratch 10`
