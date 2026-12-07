# Stage 14: Fan-out makes the tail worse

**Edit:** `metrics.py` → `fanout_tail`

## Context

A request that waits on N parallel calls is as slow as the slowest. If each has a 1% chance of being slow, none being slow has a chance of 0.99^N.

## Your task

In metrics.py, write fanout_tail(single_p99, single_p50, fanout): p50 + (p99 - p50) x (1 - 0.99 ** fanout).

## Example edit

```python
probability_all_fast = 0.99 ** fanout
```

## Predict

> With a fan-out of 100, what share of requests hit at least one p99 backend?

## Check

```bash
forja test deploy-and-debug --stage 14
```

Next: `forja stage deploy-and-debug 15`
