# Stage 43: Latent actions from unlabeled frames

**Edit:** `latent_action.py` → `infer_actions`

## Context

Snap each transition's motion to a small discrete codebook: those indices are the latent actions, learned without a single label.

## Your task

In latent_action.py, write infer_actions(): nearest(motion(a, b), codebook) for each consecutive pair.

## Example edit

```python
return [nearest(motion(a, b), codebook) for a, b in zip(frames, frames[1:])]
```

## Predict

> How many latent actions does a clip of 6 frames have?

## Check

```bash
forja test video-world-model-from-scratch --stage 43
```

Next: `forja stage video-world-model-from-scratch 44`
