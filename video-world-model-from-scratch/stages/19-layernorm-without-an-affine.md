# Stage 19: LayerNorm without an affine

**Edit:** `dit.py` → `layer_norm`

## Context

adaLN replaces LayerNorm's learned scale and shift with ones computed from the condition, so the norm itself has no affine.

## Your task

In dit.py, write layer_norm(): (x - mean) / sqrt(var + eps), population variance.

## Example edit

```python
return [(v - mean) / math.sqrt(var + eps) for v in x]
```

## Predict

> What does eps do for a constant vector?

## Check

```bash
forja test video-world-model-from-scratch --stage 19
```

Next: `forja stage video-world-model-from-scratch 20`
