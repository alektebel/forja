# Stage 21: Apply stops at the first failure

**Edit:** `apply.py` → `apply`

## Context

A cloud call can fail halfway through a plan. What was done is done: the state keeps it, and the rest is reported as pending.

## Your task

In apply.py, write apply(cloud, state, config, variables, ops): run each op with the function for its verb. On CloudError return done, the error message, and the failed op plus the rest as pending.

## Example edit

```python
except CloudError as exc:
    return {"done": done, "error": str(exc), "pending": list(ops[index:])}
```

## Predict

> Three of five creates succeed and the fourth fails. What is in the state?

## Check

```bash
forja test terraform-from-scratch --stage 21
```

Next: `forja stage terraform-from-scratch 22`
