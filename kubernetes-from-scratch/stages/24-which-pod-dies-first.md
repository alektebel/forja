# Stage 24: Which pod dies first?

**Edit:** `replicaset.py` → `deletion_order`

## Context

Scaling down should remove the pods that cost least: the one not yet scheduled before the one serving traffic, the newest before the oldest.

## Your task

In replicaset.py, write deletion_order(pods): names sorted so that no-node comes before bound, Pending before Running, not ready before ready, newer before older, then by name.

## Example edit

```python
key=lambda item: (item["node"] is not None, item["phase"] == "Running",
                  pod_ready(item), -item["created"], item["name"])
```

## Predict

> One pod is Pending and one has served for a week. Which goes?

## Check

```bash
forja test kubernetes-from-scratch --stage 24
```

Next: `forja stage kubernetes-from-scratch 25`
