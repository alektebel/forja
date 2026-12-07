# Stage 35: Rollback is a roll forward

**Edit:** `deployment.py` → `rollback`

## Context

kubectl rollout undo copies an old ReplicaSet's template back into the Deployment. The controller then rolls forward to it, and that ReplicaSet gets a new revision number.

## Your task

In deployment.py, write rollback(deploy, rss, to_revision=None): (a copy of the Deployment with that revision's template minus the hash label, highest revision + 1). None means the revision before the highest. Unknown revision: ValueError.

## Example edit

```python
return result, max(by_revision) + 1
```

## Predict

> Revisions are 1, 2, 3 and you undo. What revision is running afterwards?

## Check

```bash
forja test kubernetes-from-scratch --stage 35
```

Next: `forja stage kubernetes-from-scratch 36`
