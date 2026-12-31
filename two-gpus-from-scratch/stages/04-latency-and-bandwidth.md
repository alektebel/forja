# Stage 4: Latency and bandwidth

**Edit:** `link.py` → `fit_link`

## Context

A message of n bytes takes alpha + beta * n seconds: alpha to start, beta for each byte. From measured times, find the line closest to them.

## Your task

Least squares. beta = sum((n - mean n) (t - mean t)) / sum((n - mean n)^2); alpha = mean t - beta * mean n. Return (alpha, beta). If all sizes are the same, raise ValueError.

## Not in this stage

- Weighting the small messages more, so that alpha comes out better.

## Example

```python
>>> fit_link([0, 10, 20], [5.0, 7.0, 9.0])
(5.0, 0.2)
```

## Predict

> Messages from 1 kB to 256 MB: which ones decide beta, and which decide alpha?

## Check

```bash
forja test two-gpus-from-scratch --stage 4
```

Next: `forja stage two-gpus-from-scratch 5`
