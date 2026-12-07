# Stage 29: Scale up the new ReplicaSet

**Edit:** `deployment.py` → `new_rs_replicas`

## Context

The new ReplicaSet grows as far as the surge limit allows: the total number of pods may reach replicas + maxSurge and no more.

## Your task

In deployment.py, write new_rs_replicas(deploy, new_rs, old_rss): grow by min(room under the surge limit, what is still missing). Never exceed deploy["replicas"]; if already above, return it.

## Example edit

```python
room = desired + surge - total
```

## Predict

> 10 replicas, surge 3, 10 old pods running. How many new pods are created first?

## Check

```bash
forja test kubernetes-from-scratch --stage 29
```

Next: `forja stage kubernetes-from-scratch 30`
