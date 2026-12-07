# Stage 16: Deploy pins the digest

**Edit:** `artifact.py` → `deploy`

## Context

An environment should record what is actually running. Resolve the tag once, at deploy time, and remember the digest.

## Your task

In artifact.py, write deploy(envs, registry, env, ref): resolve the ref, store {"ref", "digest", "verified": False} in envs[env], return the digest.

## Example edit

```python
envs[env] = {"ref": ref, "digest": pinned, "verified": False}
```

## Predict

> The tag moves an hour after the deploy. What is staging running?

## Check

```bash
forja test cicd-from-scratch --stage 16
```

Next: `forja stage cicd-from-scratch 17`
