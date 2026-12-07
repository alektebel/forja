# Stage 29: One run, start to finish

**Edit:** `run.py` → `run`

## Context

terraform apply is eight steps in a fixed order, and the order is the safety: lock, read, refresh, plan, guard, apply, save, unlock.

## Your task

In run.py, write run(cloud, backend, config, schemas, variables, who): follow the four numbered steps in the docstring. Unlock in every case, and save even when apply reported an error.

## Example edit

```python
finally:
    unlock(backend, who)
```

## Predict

> The apply fails halfway. Should the state be saved?

## Check

```bash
forja test terraform-from-scratch --stage 29
```

You finished the course.
