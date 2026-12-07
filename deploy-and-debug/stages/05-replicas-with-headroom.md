# Stage 5: Replicas with headroom

**Edit:** `capacity.py` → `replicas_needed`

## Context

A fleet sized to 100% utilisation has no tail latency left. Headroom is the fraction of each replica you plan to use.

## Your task

In capacity.py, write replicas_needed: ceil(target / (per_replica x headroom)), at least 1. ValueError unless 0 < headroom <= 1.

## Example edit

```python
return max(1, math.ceil(target_rps / (per_replica_rps * headroom)))
```

## Predict

> 400 req/s at 130 per replica: how many replicas at 0.7 headroom, and at 1.0?

## Check

```bash
forja test deploy-and-debug --stage 5
```

Next: `forja stage deploy-and-debug 6`
