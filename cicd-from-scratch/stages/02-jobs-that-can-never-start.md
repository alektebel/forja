# Stage 2: Jobs that can never start

**Edit:** `pipeline.py` → `stuck_jobs`

## Context

A cycle of needs deadlocks a pipeline, and every job behind the cycle waits forever with it.

## Your task

In pipeline.py, write stuck_jobs(jobs): release every job whose needs are all released, repeat until nothing changes, and return the sorted names that were never released.

## Example edit

```python
if name not in released and all(need in released for need in spec["needs"]):
```

## Predict

> deploy needs a, and a and b need each other. Is deploy stuck?

## Check

```bash
forja test cicd-from-scratch --stage 2
```

Next: `forja stage cicd-from-scratch 3`
