# Stage 45: The whole control plane in one pass

**Edit:** `controller.py` → `sync`

## Context

Everything so far is one loop: Deployments set ReplicaSet sizes, ReplicaSets create and delete pods, the scheduler binds them. Nobody sends it events; it compares and acts.

## Your task

In controller.py, write sync(cluster): run the Deployment controller, then every ReplicaSet, then the scheduler, through the Cluster's methods. Return the number of writes. A converged cluster costs 0 writes.

## Example edit

```python
for action, argument in reconcile_rs(rs, list(cluster.pods.values())):
```

## Predict

> A node dies and nobody tells sync(). How does it find out?

## Check

```bash
forja test kubernetes-from-scratch --stage 45
```

You finished the course.
