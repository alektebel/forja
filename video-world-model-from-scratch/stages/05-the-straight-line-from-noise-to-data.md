# Stage 5: The straight line from noise to data

**Edit:** `flow.py` → `interpolate`

## Context

Flow matching trains on points along a straight line between a noise sample and a data sample. In this course t = 0 is noise and t = 1 is data.

## Your task

In flow.py, write interpolate(): (1 - t) * noise + t * data.

## Example edit

```python
return [(1 - t) * n + t * d for n, d in zip(noise, data)]
```

## Predict

> At t = 0.25, is the point closer to noise or to data?

## Check

```bash
forja test video-world-model-from-scratch --stage 5
```

Next: `forja stage video-world-model-from-scratch 6`
