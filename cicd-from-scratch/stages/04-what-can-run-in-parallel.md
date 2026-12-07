# Stage 4: What can run in parallel

**Edit:** `pipeline.py` → `waves`

## Context

Jobs that do not depend on each other can run at the same time. Grouping them into waves is what the stages column of a CI page shows.

## Your task

In pipeline.py, write waves(jobs): a list of sorted name lists. A job with no needs is in wave 0; any other is one wave after its latest need.

## Example edit

```python
level[name] = 1 + max((level[need] for need in jobs[name]["needs"]), default=-1)
```

## Predict

> A job needs one job in wave 0 and one in wave 2. Which wave is it in?

## Check

```bash
forja test cicd-from-scratch --stage 4
```

Next: `forja stage cicd-from-scratch 5`
