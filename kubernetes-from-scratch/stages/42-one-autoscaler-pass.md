# Stage 42: One autoscaler pass

**Edit:** `hpa.py` → `autoscale`

## Context

Put the pieces in order: recommend, remember, stabilize, clamp. The order matters, because the history must hold the raw recommendation.

## Your task

In hpa.py, write autoscale(hpa, current, ready, unready, history, now): recommend_with_unready, append (now, value) to history, stabilize over hpa["window"], clamp to hpa["min"]..hpa["max"].

## Example edit

```python
history.append((now, value))
```

## Predict

> Why store the recommendation before clamping it to max?

## Check

```bash
forja test kubernetes-from-scratch --stage 42
```

Next: `forja stage kubernetes-from-scratch 43`
