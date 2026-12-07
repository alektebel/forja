# Stage 23: Throttling

**Edit:** `cgroups.py` → `throttle`

## Context

When the quota is spent the container is paused until the next period. Average CPU looks low while requests stall, which is the usual reason a limit causes latency.

## Your task

In cgroups.py, write throttle(demands, quota): (time granted per period, periods throttled). Unfinished work carries into the next period; a period is throttled when work is left at its end.

## Example edit

```python
ran = min(want, quota)
backlog = want - ran
```

## Predict

> A request needs 80 ms of CPU and the quota is 50 ms per 100 ms. How long does it take?

## Check

```bash
forja test docker-from-scratch --stage 23
```

Next: `forja stage docker-from-scratch 24`
