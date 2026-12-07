# Stage 38: The autoscaler formula

**Edit:** `hpa.py` → `desired_replicas`

## Context

The whole algorithm is one proportion: if pods are twice as busy as the target, run twice as many. It always rounds up.

## Your task

In hpa.py, write desired_replicas(current, util, target): ceil(current * util / target) using integer arithmetic only.

## Example edit

```python
return -((-current * util) // target)
```

## Predict

> 3 replicas at 61% against a 60% target: how many does the formula ask for?

## Check

```bash
forja test kubernetes-from-scratch --stage 38
```

Next: `forja stage kubernetes-from-scratch 39`
