# Stage 12: Run only what changed

**Edit:** `cache.py` → `plan`

## Context

With keys for every job, a commit needs only the jobs whose key is new. A change flows downstream because each key includes the keys before it.

## Your task

In cache.py, write plan(jobs, files, cache): {"keys": {job: key}, "run": sorted jobs whose key is not in cache}. Compute keys in dependency order.

## Example edit

```python
{need: keys[need] for need in jobs[name]["needs"]}
```

## Predict

> Only a test file changed. Does build run again?

## Check

```bash
forja test cicd-from-scratch --stage 12
```

Next: `forja stage cicd-from-scratch 13`
