# Stage 18: A sinusoidal timestep embedding

**Edit:** `dit.py` → `timestep_embedding`

## Context

The noise level t enters the model as a vector. Sinusoids at many frequencies let nearby t look similar and distant t look different.

## Your task

In dit.py, write timestep_embedding(): cosines then sines of t * f_i, f_i = exp(-ln(max_period) * i / half).

## Example edit

```python
freqs = [math.exp(-math.log(max_period) * i / half) for i in range(half)]
```

## Predict

> At t = 0, what are the cosines and the sines?

## Check

```bash
forja test video-world-model-from-scratch --stage 18
```

Next: `forja stage video-world-model-from-scratch 19`
