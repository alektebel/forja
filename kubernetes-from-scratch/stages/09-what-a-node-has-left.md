# Stage 9: What a node has left

**Edit:** `scheduler.py` → `node_free`

## Context

The scheduler never measures usage. A node's free capacity is its allocatable minus what the pods bound to it requested.

## Your task

In scheduler.py, write node_free(node, pods): (millicores, bytes). Subtract pod_requests of each pod bound to this node, skipping pods whose phase is Succeeded or Failed.

## Example edit

```python
if item["node"] == node["name"] and item["phase"] not in ("Succeeded", "Failed"):
```

## Predict

> A node runs idle pods that requested all of its CPU. How much is free?

## Check

```bash
forja test kubernetes-from-scratch --stage 9
```

Next: `forja stage kubernetes-from-scratch 10`
