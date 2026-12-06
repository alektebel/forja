# Stage 7: The flow-matching loss

**Edit:** `flow.py` → `fm_loss`

## Context

Training is regression: predicted velocity against the target, mean squared error.

## Your task

In flow.py, write fm_loss(): the mean of (pred - (data - noise))^2.

## Example edit

```python
target = velocity_target(noise, data)
return sum((p - v) ** 2 for p, v in zip(pred, target)) / len(pred)
```

## Predict

> A network that outputs the data itself: what loss does it get?

## Check

```bash
forja test video-world-model-from-scratch --stage 7
```

Next: `forja stage video-world-model-from-scratch 8`
