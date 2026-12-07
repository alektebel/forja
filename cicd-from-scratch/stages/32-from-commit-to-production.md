# Stage 32: From commit to production

**Edit:** `release.py` → `release`

## Context

Put the chain together: plan with the cache, push, deploy to staging, smoke-test, run the canary, promote the digest. Any no leaves production as it was.

## Your task

In release.py, write release(...): follow the four numbered steps in the docstring and return {"ran", "digest", "result", "prod"}.

## Example edit

```python
envs.update(promote(envs, "staging", "prod"))
```

## Predict

> The tag is moved while the canary runs. Which digest reaches production?

## Check

```bash
forja test cicd-from-scratch --stage 32
```

You finished the course.
