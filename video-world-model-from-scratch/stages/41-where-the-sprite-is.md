# Stage 41: Where the sprite is

**Edit:** `latent_action.py` → `centroid`

## Context

Genie learns controls from video with no controller data. The first signal is motion: where the content moved between two frames.

## Your task

In latent_action.py, write centroid(): mass-weighted (row, col) of the flattened grid. Raise ValueError for an empty frame.

## Example edit

```python
r = sum(v * (i // SIZE) for i, v in enumerate(frame)) / total
```

## Predict

> Half the mass at (0, 0) and half at (0, 3): where is the centroid?

## Check

```bash
forja test video-world-model-from-scratch --stage 41
```

Next: `forja stage video-world-model-from-scratch 42`
