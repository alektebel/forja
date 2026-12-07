# Stage 33: Run a rollout to rest

**Edit:** `deployment.py` → `run_rollout`

## Context

A rollout is the step repeated while the kubelet reports which pods became available. Run it and you can check both limits on every round.

## Your task

In deployment.py, write run_rollout(deploy, new_rs, old_rss, kubelet, max_rounds=50): apply each step, set each ReplicaSet's available to kubelet(rs), record (total replicas, total available), and stop when a step changes nothing.

## Example edit

```python
if all(target[rs["name"]] == rs["replicas"] for rs in everyone):
    break
```

## Predict

> With a new version that never gets ready, where does the rollout stop?

## Check

```bash
forja test kubernetes-from-scratch --stage 33
```

Next: `forja stage kubernetes-from-scratch 34`
