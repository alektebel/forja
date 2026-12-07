# Stage 25: Serving: queueing with nothing else wrong

**Edit:** `diagnose.py` → `diagnose_serving`

## Context

Slow first tokens with a healthy cache and no preemption point at queueing. Nothing proves it, so the diagnosis says so.

## Your task

In diagnose_serving, after the cache rules: when ttft_p99_ms is above about 2000, return OVERLOADED with confidence="medium".

## Example edit

```python
return Diagnosis(OVERLOADED, [...], "add replicas or shed load", confidence="medium")
```

## Predict

> Why is this call less certain than the one with preemption?

## Check

```bash
forja test deploy-and-debug --stage 25
```

Next: `forja stage deploy-and-debug 26`
