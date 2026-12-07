# Stage 20: Endpoints of a Service

**Edit:** `service.py` → `endpoints`

## Context

A Service is a stable address with a selector behind it. The endpoints list is recomputed from the pods, and it is where readiness turns into routing.

## Your task

In service.py, write endpoints(service, pods): the sorted IPs of pods in the Service's namespace that match its selector, are ready and have an IP. A Service with no selector, or an empty one, has none.

## Example edit

```python
if not service["selector"]:
    return []
```

## Predict

> A pod matches the selector but is still starting. Does it get traffic?

## Check

```bash
forja test kubernetes-from-scratch --stage 20
```

Next: `forja stage kubernetes-from-scratch 21`
