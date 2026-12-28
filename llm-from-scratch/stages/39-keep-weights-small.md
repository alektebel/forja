# Stage 39: Keep weights small

**Edit:** `train.py` → `decay`

## Context

Weights that keep growing memorise instead of learn. Pull them gently towards 0.

## Your task

Return a matrix with lr * rate of itself removed. Return arrays with fewer than 2 dimensions as they are.

## Example

```python
>>> decay(np.array([[10.0]]), 0.5, 0.2)
array([[9.]])
```

## Predict

> Norm gains start at 1. What happens to the signal if they shrink towards 0?

## Check

```bash
forja test llm-from-scratch --stage 39
```

Next: `forja stage llm-from-scratch 40`
