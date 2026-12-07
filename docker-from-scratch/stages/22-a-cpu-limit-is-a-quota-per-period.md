# Stage 22: A CPU limit is a quota per period

**Edit:** `cgroups.py` → `cpu_quota`

## Context

--cpus 0.5 does not give half a core. It gives 50 ms of CPU in every 100 ms period.

## Your task

In cgroups.py, write cpu_quota(cpus, period=100000): int(Fraction(cpus) * period) microseconds. ValueError when cpus is not a positive number.

## Example edit

```python
return int(amount * period)
```

## Predict

> What quota does --cpus 1.5 set with the default period?

## Check

```bash
forja test docker-from-scratch --stage 22
```

Next: `forja stage docker-from-scratch 23`
