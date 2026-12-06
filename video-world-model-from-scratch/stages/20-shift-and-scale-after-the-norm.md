# Stage 20: Shift and scale after the norm

**Edit:** `dit.py` → `modulate`

## Context

The condition steers each token through a shift and a scale after the norm. The scale is written as 1 + scale so that zero means no change.

## Your task

In dit.py, write modulate(): layer_norm(x) * (1 + scale) + shift.

## Example edit

```python
return [n * (1 + sc) + sh for n, sh, sc in zip(layer_norm(x), shift, scale)]
```

## Predict

> With scale = 0, does a token keep its normalized value or become zero?

## Check

```bash
forja test video-world-model-from-scratch --stage 20
```

Next: `forja stage video-world-model-from-scratch 21`
