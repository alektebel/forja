# Stage 23: Status is counted, never remembered

**Edit:** `replicaset.py` → `rs_status`

## Context

A controller that adds one to a counter each time it creates a pod is wrong after the first crash. Status is recounted from what exists.

## Your task

In replicaset.py, write rs_status(rs, pods, now, min_ready_seconds=0): {"replicas", "ready", "available"} over the active claimed pods.

## Example edit

```python
mine = active(claim(rs, pods))
```

## Predict

> Four pods exist, two are ready, one has been ready for 10 seconds. With minReadySeconds 10, what is available?

## Check

```bash
forja test kubernetes-from-scratch --stage 23
```

Next: `forja stage kubernetes-from-scratch 24`
