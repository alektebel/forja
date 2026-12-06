# Stage 3: The VAE loss

**Edit:** `vae.py` → `elbo_loss`

## Context

The VAE trains on reconstruction plus KL. beta trades sharp reconstructions for a smooth latent space; latent diffusion uses a small beta.

## Your task

In vae.py, write elbo_loss(): summed squared error between x and x_hat, plus beta * kl_standard_normal(mu, logvar).

## Example edit

```python
rec = sum((a - b) ** 2 for a, b in zip(x, x_hat))
return rec + beta * kl_standard_normal(mu, logvar)
```

## Predict

> If beta is 0, what stops the latents from drifting far from zero?

## Check

```bash
forja test video-world-model-from-scratch --stage 3
```

Next: `forja stage video-world-model-from-scratch 4`
