# Stage 36: The nearest code

**Edit:** `vq.py` → `nearest`

## Context

The other road to video: discrete tokens plus an autoregressive transformer (VQ-VAE, IRIS, Genie). Quantization maps each encoder vector to its nearest codebook entry.

## Your task

In vq.py, write nearest(): the index of the code with the smallest squared distance, ties to the lowest index.

## Example edit

```python
d = sqdist(vec, code)
if best_d is None or d < best_d:
    best, best_d = i, d
```

## Predict

> Two codes equally far: which index wins?

## Check

```bash
forja test video-world-model-from-scratch --stage 36
```

Next: `forja stage video-world-model-from-scratch 37`
