# Stage 4: Scale latents to unit variance

**Edit:** `vae.py` → `scale_factor`

## Context

The diffusion model assumes unit-variance inputs. VAE latents are not; Stable Diffusion multiplies them by a measured constant (0.18215) before training.

## Your task

In vae.py, write scale_factor(): 1 / population std of every value in the batch, measured around the mean. Raise ValueError for zero variance.

## Example edit

```python
values = [v for z in latents for v in z]
mean = sum(values) / len(values)
var = sum((v - mean) ** 2 for v in values) / len(values)
```

## Predict

> Latents 5 and 7: is the std about zero or about 6?

## Check

```bash
forja test video-world-model-from-scratch --stage 4
```

Next: `forja stage video-world-model-from-scratch 5`
