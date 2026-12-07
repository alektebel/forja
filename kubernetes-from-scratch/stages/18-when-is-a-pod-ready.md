# Stage 18: When is a pod ready?

**Edit:** `probes.py` → `pod_ready`

## Context

Ready is the one bit that load balancers and rollouts read. A pod that is shutting down stops being ready before its process stops.

## Your task

In probes.py, write pod_ready(pod): True when the phase is Running, every container is ready, and the pod is not deleting.

## Example edit

```python
return (pod["phase"] == "Running" and not pod["deleting"]
        and all(item["ready"] for item in pod["containers"]))
```

## Predict

> A terminating pod still answers requests. Is it ready?

## Check

```bash
forja test kubernetes-from-scratch --stage 18
```

Next: `forja stage kubernetes-from-scratch 19`
