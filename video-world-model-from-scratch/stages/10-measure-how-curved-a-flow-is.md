# Stage 10: Measure how curved a flow is

**Edit:** `flow.py` → `one_step_error`

## Context

If the learned flow were straight, one Euler step would be enough. Rectified flow's reflow retrains on its own (noise, sample) pairs to straighten it; this is the number reflow drives down.

## Your task

In flow.py, write one_step_error(): the distance between euler_sample with timesteps(n) and with [0.0, 1.0].

## Example edit

```python
many = euler_sample(velocity_fn, noise, timesteps(n))
one = euler_sample(velocity_fn, noise, [0.0, 1.0])
```

## Predict

> Why does a straight flow give zero?

## Check

```bash
forja test video-world-model-from-scratch --stage 10
```

Next: `forja stage video-world-model-from-scratch 11`
