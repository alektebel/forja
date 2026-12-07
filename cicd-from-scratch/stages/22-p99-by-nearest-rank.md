# Stage 22: p99 by nearest rank

**Edit:** `rollout.py` → `percentile`

## Context

Averages hide the slow requests users complain about. Canary analysis looks at the 99th percentile, and the simplest exact definition is nearest rank.

## Your task

In rollout.py, write percentile(values, p): sort a copy and return the value at rank ceil(p / 100 * n), counting from 1, in integer arithmetic. No values: ValueError.

## Example edit

```python
rank = -(-p * len(ordered) // 100)
```

## Predict

> With three samples, which one is the p99?

## Check

```bash
forja test cicd-from-scratch --stage 22
```

Next: `forja stage cicd-from-scratch 23`
