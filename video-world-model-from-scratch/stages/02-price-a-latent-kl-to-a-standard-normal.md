# Stage 2: Price a latent: KL to a standard normal

**Edit:** `vae.py` → `kl_standard_normal`

## Context

Without a price on the latent, the encoder spreads codes far apart and the decoder memorises them. The KL to N(0, 1) is that price, in closed form.

## Your task

In vae.py, write kl_standard_normal(): 0.5 * sum(mu^2 + exp(logvar) - 1 - logvar).

## Example edit

```python
return 0.5 * sum(m * m + math.exp(lv) - 1 - lv for m, lv in zip(mu, logvar))
```

## Predict

> What does it cost when mu = 0 and logvar = 0?

## Check

```bash
forja test video-world-model-from-scratch --stage 2
```

Next: `forja stage video-world-model-from-scratch 3`
