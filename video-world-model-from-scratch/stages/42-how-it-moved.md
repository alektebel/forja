# Stage 42: How it moved

**Edit:** `latent_action.py` → `motion`

## Context

Motion is the change in position, independent of where on the grid it happened. That is what makes it an action rather than a location.

## Your task

In latent_action.py, write motion(): centroid(nxt) - centroid(prev).

## Example edit

```python
return sub(centroid(nxt), centroid(prev))
```

## Predict

> Does moving right from (0, 0) and from (2, 2) give the same motion?

## Check

```bash
forja test video-world-model-from-scratch --stage 42
```

Next: `forja stage video-world-model-from-scratch 43`
