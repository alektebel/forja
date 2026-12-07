# Stage 10: Percentiles

**Edit:** `metrics.py` → `percentile`

## Context

A percentile is a rank in the sorted samples. It is the number that describes what your slowest users get.

## Your task

In metrics.py, write percentile(values, q): sort a copy, take the element at round(q x (n - 1)), clamped to the last one. 0.0 for an empty input.

## Example edit

```python
index = min(int(q * (len(ordered) - 1) + 0.5), len(ordered) - 1)
```

## Predict

> The median and the p99 of [1, 2, 3, 4, 100].

## Check

```bash
forja test deploy-and-debug --stage 10
```

Next: `forja stage deploy-and-debug 11`
