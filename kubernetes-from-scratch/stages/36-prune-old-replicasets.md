# Stage 36: Prune old ReplicaSets

**Edit:** `deployment.py` → `prune_history`

## Context

Old ReplicaSets at 0 replicas are the history that makes rollback possible. revisionHistoryLimit says how many to keep.

## Your task

In deployment.py, write prune_history(new_rs, old_rss, limit): names of the old ReplicaSets at 0 replicas to delete, oldest revision first, keeping the `limit` newest. Never one with replicas, never the new one.

## Example edit

```python
extra = len(history) - limit
```

## Predict

> With revisionHistoryLimit 0, can you still roll back?

## Check

```bash
forja test kubernetes-from-scratch --stage 36
```

Next: `forja stage kubernetes-from-scratch 37`
