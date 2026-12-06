# Stage 9: Integrate from noise to data

**Edit:** `flow.py` → `euler_sample`

## Context

Generation integrates the learned velocity from noise (t = 0) to data (t = 1). Euler is the simplest integrator: take the velocity at the start of each step.

## Your task

In flow.py, write euler_sample(): for each pair (a, b) in ts, x += (b - a) * velocity_fn(x, a). Do not modify noise.

## Example edit

```python
for a, b in zip(ts, ts[1:]):
    v = velocity_fn(x, a)
    x = [xi + (b - a) * vi for xi, vi in zip(x, v)]
```

## Predict

> With velocity v(x, t) = t and steps at 0 and 0.5, where does x end?

## Check

```bash
forja test video-world-model-from-scratch --stage 9
```

Next: `forja stage video-world-model-from-scratch 10`
