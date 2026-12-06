# Stage 6: The velocity the network learns

**Edit:** `flow.py` → `velocity_target`

## Context

The network does not predict the clean frame. It predicts the velocity of the line it is on, which is the same at every t.

## Your task

In flow.py, write velocity_target(): data - noise.

## Example edit

```python
return [d - n for n, d in zip(noise, data)]
```

## Predict

> Why is the velocity the same at t = 0.1 and t = 0.9?

## Check

```bash
forja test video-world-model-from-scratch --stage 6
```

Next: `forja stage video-world-model-from-scratch 7`
