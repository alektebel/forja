# Stage 5: Input variables

**Edit:** `values.py` → `resolve_vars`

## Context

Variables make one configuration serve several environments. A required one that is missing, or a given one nobody declared, is caught before anything is planned.

## Your task

In values.py, write resolve_vars(declared, given): given values win over defaults; a variable with no default and no given value is a ValueError; so is a given variable that was not declared.

## Example edit

```python
elif "default" in spec:
    values[name] = spec["default"]
```

## Predict

> You pass -var sise=large and the variable is called size. What should happen?

## Check

```bash
forja test terraform-from-scratch --stage 5
```

Next: `forja stage terraform-from-scratch 6`
