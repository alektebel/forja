# Stage 31: Generate frame by frame

**Edit:** `forcing.py` → `rollout`

## Context

At play time there are no real frames after the first. Each new frame comes from the model's last output and the player's action.

## Your task

In forcing.py, write rollout(model, first, actions): start from a copy of first; append model(last, action) for each action.

## Example edit

```python
frames = [list(first)]
for action in actions:
    frames.append(model(frames[-1], action))
```

## Predict

> Which frame does the model see when it makes the third frame?

## Check

```bash
forja test video-world-model-from-scratch --stage 31
```

Next: `forja stage video-world-model-from-scratch 32`
