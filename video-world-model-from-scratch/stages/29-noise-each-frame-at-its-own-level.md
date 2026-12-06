# Stage 29: Noise each frame at its own level

**Edit:** `forcing.py` → `noisy_sequence`

## Context

Each frame is mixed with its own noise at its own level.

## Your task

In forcing.py, write noisy_sequence(): interpolate(noise_i, frame_i, level_i) for each frame. Raise ValueError on length mismatch.

## Example edit

```python
return [interpolate(n, f, t) for f, n, t in zip(frames, noises, levels)]
```

## Predict

> Level 1.0: is the frame clean or pure noise?

## Check

```bash
forja test video-world-model-from-scratch --stage 29
```

Next: `forja stage video-world-model-from-scratch 30`
