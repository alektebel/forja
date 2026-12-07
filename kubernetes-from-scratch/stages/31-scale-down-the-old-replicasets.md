# Stage 31: Scale down the old ReplicaSets

**Edit:** `deployment.py` → `scale_down_old`

## Context

Old pods leave only as fast as availability allows. This one subtraction is why a broken image does not cause an outage.

## Your task

In deployment.py, write scale_down_old(deploy, new_rs, old_rss): {name: replicas}. The spare is total available minus (replicas - max_unavailable); take it from the oldest ReplicaSet first.

## Example edit

```python
spare = (new_rs["available"] + sum(rs["available"] for rs in old_rss)
         - (deploy["replicas"] - unavailable))
```

## Predict

> The new pods never become ready. How many old pods are ever removed?

## Check

```bash
forja test kubernetes-from-scratch --stage 31
```

Next: `forja stage kubernetes-from-scratch 32`
