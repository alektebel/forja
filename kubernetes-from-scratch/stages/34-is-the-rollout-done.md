# Stage 34: Is the rollout done?

**Edit:** `deployment.py` → `rollout_status`

## Context

kubectl rollout status has to tell finished from stuck. A rollout that makes no progress for progressDeadlineSeconds is reported as failed, and nothing is rolled back for you.

## Your task

In deployment.py, write rollout_status(deploy, new_rs, old_rss, now): "complete", "stalled" (more than progress_deadline since last_progress) or "progressing".

## Example edit

```python
if now - deploy["last_progress"] > deploy["progress_deadline"]:
    return "stalled"
```

## Predict

> All new pods are available but one old pod is still running. Complete?

## Check

```bash
forja test kubernetes-from-scratch --stage 34
```

Next: `forja stage kubernetes-from-scratch 35`
