# Stage 12: What the mean hides

**Edit:** `metrics.py` → `why_not_the_mean`

## Context

On a heavy-tailed distribution the average is not typical of anything: nearly every sample is below it and a few are far above.

## Your task

In metrics.py, write why_not_the_mean(values): mean, p99, p99_over_mean, and fraction_above_mean (samples strictly above the mean, over all samples).

## Example edit

```python
sum(1 for v in values if v > stats["mean"]) / len(values)
```

## Predict

> 99 requests take 10 ms and one takes 1000 ms. What fraction is above the mean?

## Check

```bash
forja test deploy-and-debug --stage 12
```

Next: `forja stage deploy-and-debug 13`
