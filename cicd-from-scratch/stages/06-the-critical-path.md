# Stage 6: The critical path

**Edit:** `pipeline.py` → `critical_path`

## Context

With unlimited runners a pipeline still cannot be faster than its slowest chain of needs. That chain is the only place where speeding up a job helps.

## Your task

In pipeline.py, write critical_path(jobs): (total seconds, [job names]) of the longest chain. Between equal chains take the list that sorts first.

## Example edit

```python
best[name] = (-before[0] + jobs[name]["duration"], before[1] + [name])
```

## Predict

> You halve the time of a job that is not on the critical path. How much faster is the pipeline?

## Check

```bash
forja test cicd-from-scratch --stage 6
```

Next: `forja stage cicd-from-scratch 7`
