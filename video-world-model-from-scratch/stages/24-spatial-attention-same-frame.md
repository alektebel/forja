# Stage 24: Spatial attention: same frame

**Edit:** `masks.py` → `spatial_mask`

## Context

Full attention over T frames of N tokens costs (TN)^2. TimeSformer factorises it: attend within the frame, then across time. This is the first half.

## Your task

In masks.py, write spatial_mask(): True when two tokens share a frame.

## Example edit

```python
return [[p[0] == q[0] for q in positions] for p in positions]
```

## Predict

> For 16 frames of 256 tokens, how many pairs does spatial attention score compared with full?

## Check

```bash
forja test video-world-model-from-scratch --stage 24
```

Next: `forja stage video-world-model-from-scratch 25`
