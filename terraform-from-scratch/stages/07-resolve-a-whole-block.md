# Stage 7: Resolve a whole block

**Edit:** `values.py` → `resolve`

## Context

A resource's attributes are nested data. Resolving them means interpolating every string wherever it sits, and leaving numbers and booleans alone.

## Your task

In values.py, write resolve(value, state, variables): a copy with every string interpolated, through dicts and lists of any depth.

## Example edit

```python
return {key: resolve(item, state, variables) for key, item in value.items()}
```

## Predict

> One attribute is unknown. Are the others unknown too?

## Check

```bash
forja test terraform-from-scratch --stage 7
```

Next: `forja stage terraform-from-scratch 8`
