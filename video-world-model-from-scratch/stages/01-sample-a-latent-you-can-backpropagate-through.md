# Stage 1: Sample a latent you can backpropagate through

**Edit:** `vae.py` → `reparameterize`

## Context

A VAE encoder outputs a mean and a log-variance, not a sample. To train through the sampling step, draw eps outside the network and compute z from it.

## Your task

In vae.py, write reparameterize(): mu + exp(logvar / 2) * eps, element by element.

## Example edit

```python
return [m + math.exp(0.5 * lv) * e for m, lv, e in zip(mu, logvar, eps)]
```

## Predict

> logvar is log 4. What is the standard deviation?

## Check

```bash
forja test video-world-model-from-scratch --stage 1
```

Next: `forja stage video-world-model-from-scratch 2`
