# Stage 23: Serving: prefix caching is off

**Edit:** `diagnose.py` → `diagnose_serving`

## Context

Latency is up but nothing is starved. A hit rate of zero is configuration: caching is disabled, or a per-request field defeats the hash.

## Your task

In diagnose_serving, after the preemption rule: when prefix_cache_hit_rate is below about 0.05, return PREFIX_CACHE_OFF.

## Example edit

```python
if hit_rate < 0.05:
    return Diagnosis(PREFIX_CACHE_OFF, ...)
```

## Predict

> No preemption, normal load, hit rate 0. Capacity problem or configuration?

## Check

```bash
forja test deploy-and-debug --stage 23
```

Next: `forja stage deploy-and-debug 24`
