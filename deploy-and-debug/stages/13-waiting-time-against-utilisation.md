# Stage 13: Waiting time against utilisation

**Edit:** `metrics.py` → `queueing_delay`

## Context

Latency does not degrade gracefully as a fleet fills. The wait is the service time times u / (1 - u).

## Your task

In metrics.py, write queueing_delay(utilization, service_time_ms): service_time x u / (1 - u), and infinity at u >= 1.

## Example edit

```python
return service_time_ms * utilization / (1 - utilization)
```

## Predict

> A 100 ms service at 50% utilisation, and at 90%: how long is the wait?

## Check

```bash
forja test deploy-and-debug --stage 13
```

Next: `forja stage deploy-and-debug 14`
