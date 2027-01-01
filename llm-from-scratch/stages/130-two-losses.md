# Stage 130: Two losses

**Edit:** `ahead.py` → `mtp_loss`

## Context

At t the model predicts y[t]. The MTP block, given h[t] and y[t], predicts y[t + 1]. So it uses all but the last position.

## Your task

h = hidden. main = cross_entropy(scores(params, h), y). later = look_ahead(params, cfg, h[:, :-1], y[:, :-1]). Return main + cross_entropy(scores(params, later), y[:, 1:]) * weight.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = weights(cfg)
>>> float(mtp_loss(p, cfg, np.array([[1, 2, 3]]), np.array([[2, 3, 4]]), 0.0).data) > 0
True
```

## Predict

> The MTP loss also reaches the main model's weights. Good or bad for its own loss?

## Check

```bash
forja test llm-from-scratch --stage 130
```

Next: `forja stage llm-from-scratch 131`
