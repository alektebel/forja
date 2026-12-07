# Stage 20: Serving: one slow replica

**Edit:** `diagnose.py` → `diagnose_serving`

## Context

You get a MetricSnapshot and no label. Start with what is uneven: one bad host drags every fleet average, so every later rule would misfire if this one came later.

## Your task

In diagnose.py, start diagnose_serving: when snapshot.spread("itl_p99_ms") is above about 1.8, return a Diagnosis with cause SLOW_REPLICA, the index of the slowest replica in the evidence, and an action. Leave the raise NotImplementedError at the end for the cases you have not written.

## Example edit

```python
if snapshot.spread("itl_p99_ms") > 1.8:
    return Diagnosis(SLOW_REPLICA, [...], "drain replica ...")
```

## Predict

> Three replicas at 12 ms per token and one at 70 ms. What does the fleet average say?

## Check

```bash
forja test deploy-and-debug --stage 20
```

Next: `forja stage deploy-and-debug 21`
