# Stage 32: One step of a rolling update

**Edit:** `deployment.py` → `rollout_step`

## Context

Each pass of the controller makes one kind of change and then looks again. Small steps keep both limits true at every moment.

## Your task

In deployment.py, write rollout_step(deploy, new_rs, old_rss): {name: replicas} for every ReplicaSet. If the new one can grow, only grow it. Otherwise clean up unhealthy old pods, then scale down what can be spared.

## Example edit

```python
if grown != new_rs["replicas"]:
    return result
```

## Predict

> Does one pass ever grow the new ReplicaSet and shrink an old one together?

## Check

```bash
forja test kubernetes-from-scratch --stage 32
```

Next: `forja stage kubernetes-from-scratch 33`
