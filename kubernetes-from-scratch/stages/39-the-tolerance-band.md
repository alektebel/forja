# Stage 39: The tolerance band

**Edit:** `hpa.py` → `recommend`

## Context

The bare formula adds a pod for one percent over target and removes it a minute later. A 10% tolerance around the target stops that.

## Your task

In hpa.py, write recommend(current, util, target, tolerance=Fraction(1, 10)): return current when abs(util/target - 1) <= tolerance, else desired_replicas.

## Example edit

```python
if abs(Fraction(util, target) - 1) <= tolerance:
    return current
```

## Predict

> Utilization 55% against a target of 50%: does the autoscaler act?

## Check

```bash
forja test kubernetes-from-scratch --stage 39
```

Next: `forja stage kubernetes-from-scratch 40`
