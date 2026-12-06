# Video World Model From Scratch



**44 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke video-world-model-from-scratch
```

## Your first stage

A VAE encoder outputs a mean and a log-variance, not a sample. To train through the sampling step, draw eps outside the network and compute z from it.

In vae.py, write reparameterize(): mu + exp(logvar / 2) * eps, element by element.

```python
return [m + math.exp(0.5 * lv) * e for m, lv, e in zip(mu, logvar, eps)]
```

Predict: logvar is log 4. What is the standard deviation?

```bash
forja guide video-world-model-from-scratch 1
forja test video-world-model-from-scratch --stage 1
```
