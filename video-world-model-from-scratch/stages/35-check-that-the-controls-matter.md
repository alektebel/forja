# Stage 35: Check that the controls matter

**Edit:** `conditioning.py` → `action_sensitivity`

## Context

A world model can learn to ignore its controls, because most frames look like the previous frame. Before trusting action conditioning, measure it.

## Your task

In conditioning.py, write action_sensitivity(): for each action except the no-op, mse(model(frame, action), model(frame, noop)).

## Example edit

```python
base = model(frame, noop)
return {a: mse(model(frame, a), base) for a in actions if a != noop}
```

## Predict

> In a corner, is pressing into the wall different from doing nothing?

## Check

```bash
forja test video-world-model-from-scratch --stage 35
```

Next: `forja stage video-world-model-from-scratch 36`
