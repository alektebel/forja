# Stage 28: A noise level per frame

**Edit:** `forcing.py` → `independent_levels`

## Context

Ordinary video diffusion uses one noise level for the whole clip. Diffusion forcing draws one per frame, so the model learns to denoise the next frame next to a past that is itself noisy.

## Your task

In forcing.py, write independent_levels(n, rng): n draws of rng.random(), in order.

## Example edit

```python
return [rng.random() for _ in range(n)]
```

## Predict

> Why pass an rng instead of calling random.random()?

## Check

```bash
forja test video-world-model-from-scratch --stage 28
```

Next: `forja stage video-world-model-from-scratch 29`
