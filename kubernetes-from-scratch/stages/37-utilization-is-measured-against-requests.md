# Stage 37: Utilization is measured against requests

**Edit:** `hpa.py` → `utilization`

## Context

The autoscaler's 70% means 70% of what the pods requested. It is the total used over the total requested, which is not the average of each pod's percentage.

## Your task

In hpa.py, write utilization(pods): sum of usage * 100 // sum of request, as an int. Raise ValueError for an empty list or a pod whose request is 0.

## Example edit

```python
return sum(item["usage"] for item in pods) * 100 // sum(item["request"] for item in pods)
```

## Predict

> One pod uses 900m of 1000m and another 10m of 100m. What is the utilization?

## Check

```bash
forja test kubernetes-from-scratch --stage 37
```

Next: `forja stage kubernetes-from-scratch 38`
