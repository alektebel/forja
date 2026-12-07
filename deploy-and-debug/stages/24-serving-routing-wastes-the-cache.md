# Stage 24: Serving: routing wastes the cache

**Edit:** `diagnose.py` → `diagnose_serving`

## Context

Caching is on but a shared prefix lands on every replica, so each one keeps evicting it. The hit rate is poor without being zero.

## Your task

In diagnose_serving, after the cache-off rule: when the hit rate is below about 0.70, return BAD_ROUTING.

## Example edit

```python
if hit_rate < 0.70:
    return Diagnosis(BAD_ROUTING, ...)
```

## Predict

> Hit rate 50%, load even across replicas. What should the load balancer do differently?

## Check

```bash
forja test deploy-and-debug --stage 24
```

Next: `forja stage deploy-and-debug 25`
