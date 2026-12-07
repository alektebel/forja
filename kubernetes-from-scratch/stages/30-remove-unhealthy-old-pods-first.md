# Stage 30: Remove unhealthy old pods first

**Edit:** `deployment.py` → `cleanup_unhealthy`

## Context

An old pod that is not available serves nobody. Removing it costs no availability, so the controller does that before touching healthy ones.

## Your task

In deployment.py, write cleanup_unhealthy(deploy, new_rs, old_rss): {name: replicas} after removing unavailable old pods, oldest ReplicaSet first, within the budget in the docstring.

## Example edit

```python
cut = min(budget, rs["replicas"] - rs["available"])
```

## Predict

> Why are the new pods that are not available yet subtracted from the budget?

## Check

```bash
forja test kubernetes-from-scratch --stage 30
```

Next: `forja stage kubernetes-from-scratch 31`
