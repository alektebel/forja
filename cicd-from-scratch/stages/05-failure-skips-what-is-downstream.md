# Stage 5: Failure skips what is downstream

**Edit:** `pipeline.py` → `outcomes`

## Context

When tests fail, the build and the deploy must not run. They are skipped, which is a different thing from failed: nobody learns anything about them.

## Your task

In pipeline.py, write outcomes(jobs, passes): {job: "success" | "failed" | "skipped"}. A job runs only when every need succeeded.

## Example edit

```python
if any(result[need] != "success" for need in jobs[name]["needs"]):
    result[name] = "skipped"
```

## Predict

> test fails and build would have failed too. What is build's status?

## Check

```bash
forja test cicd-from-scratch --stage 5
```

Next: `forja stage cicd-from-scratch 6`
