# Stage 8: A sampling schedule with a shift

**Edit:** `flow.py` → `timesteps`

## Context

Sampling steps do not have to be even. Wan and SD3 shift the schedule so more steps go to the noisy end, where a large video still has its layout undecided.

## Your task

In flow.py, write timesteps(n, shift): for i in 0..n, sigma = 1 - i/n, sigma' = shift*sigma / (1 + (shift-1)*sigma), t = 1 - sigma'. Raise ValueError when n < 1.

## Example edit

```python
sigma = 1 - i / n
shifted = shift * sigma / (1 + (shift - 1) * sigma)
out.append(1 - shifted)
```

## Predict

> With shift 3, is the first step shorter or longer than 1/n?

## Check

```bash
forja test video-world-model-from-scratch --stage 8
```

Next: `forja stage video-world-model-from-scratch 9`
