# Stage 5: QoS class

**Edit:** `quantity.py` → `qos_class`

## Context

When a node runs out of memory the kubelet evicts BestEffort pods first, then Burstable, and Guaranteed last. The class is derived from requests and limits; you never set it.

## Your task

In quantity.py, write qos_class(pod): "BestEffort" when nothing is set anywhere, "Guaranteed" when every container has cpu and memory limits and its requests equal them, otherwise "Burstable".

## Example edit

```python
if all(not c["requests"] and not c["limits"] for c in items):
    return "BestEffort"
```

## Predict

> A pod with limits and no requests: Burstable or Guaranteed?

## Check

```bash
forja test kubernetes-from-scratch --stage 5
```

Next: `forja stage kubernetes-from-scratch 6`
