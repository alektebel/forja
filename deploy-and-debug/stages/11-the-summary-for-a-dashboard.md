# Stage 11: The summary for a dashboard

**Edit:** `metrics.py` → `summarize`

## Context

One dict with the numbers worth plotting together: count, mean and the tail.

## Your task

In metrics.py, write summarize(values): count, mean, p50, p90, p99, p999 and max. For an empty input, the same keys with zeros.

## Example edit

```python
"p99": percentile(values, 0.99)
```

## Predict

> For the values 1..100, which is larger: the mean or the p50?

## Check

```bash
forja test deploy-and-debug --stage 11
```

Next: `forja stage deploy-and-debug 12`
