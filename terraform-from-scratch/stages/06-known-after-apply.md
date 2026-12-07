# Stage 6: Known after apply

**Edit:** `values.py` → `interpolate`

## Context

At plan time the id of a resource that does not exist yet cannot be known. The plan carries it as unknown, and anything built from an unknown is unknown.

## Your task

In values.py, write interpolate(text, state, variables) using the provided _lookup(). Any unknown reference makes the result UNKNOWN; a string that is exactly one reference returns the value with its type; otherwise substitute str() of each value.

## Example edit

```python
if any(value == UNKNOWN for value in values):
    return UNKNOWN
```

## Predict

> What is "http://${instance.web.ip}/health" before the instance exists?

## Check

```bash
forja test terraform-from-scratch --stage 6
```

Next: `forja stage terraform-from-scratch 7`
