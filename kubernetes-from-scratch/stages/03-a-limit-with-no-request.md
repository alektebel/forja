# Stage 3: A limit with no request

**Edit:** `quantity.py` → `container_requests`

## Context

The scheduler reserves what a container requests. When only a limit is written, Kubernetes sets the request equal to the limit.

## Your task

In quantity.py, write container_requests(container): (millicores, bytes). Use the request; if it is missing use the limit; if both are missing use 0.

## Example edit

```python
cpu = requests.get("cpu", limits.get("cpu"))
```

## Predict

> A container with a 1-core limit and no request: how much does the scheduler reserve?

## Check

```bash
forja test kubernetes-from-scratch --stage 3
```

Next: `forja stage kubernetes-from-scratch 4`
