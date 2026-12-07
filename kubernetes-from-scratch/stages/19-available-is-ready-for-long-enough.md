# Stage 19: Available is ready for long enough

**Edit:** `probes.py` → `available`

## Context

A rollout moves on when new pods are available, not merely ready. minReadySeconds makes a pod prove itself before an old one is removed.

## Your task

In probes.py, write available(pod, now, min_ready_seconds=0): True when the pod is ready and has been since at least min_ready_seconds ago.

## Example edit

```python
return now - pod["ready_since"] >= min_ready_seconds
```

## Predict

> A pod became ready 9 seconds ago and minReadySeconds is 10. Is it available?

## Check

```bash
forja test kubernetes-from-scratch --stage 19
```

Next: `forja stage kubernetes-from-scratch 20`
