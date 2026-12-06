# Stage 17: Attention sees relative position only

**Edit:** `rope.py` → `score`

## Context

This is the property RoPE exists for: the score depends only on the offset between query and key, so a model trained on short clips can attend the same way at frame 500.

## Your task

In rope.py, write score(): dot(rope_3d(q, pos_q), rope_3d(k, pos_k)).

## Example edit

```python
return dot(rope_3d(q, pos_q, split), rope_3d(k, pos_k, split))
```

## Predict

> Shift both positions by (2, 2, 5). Does the score change?

## Check

```bash
forja test video-world-model-from-scratch --stage 17
```

Next: `forja stage video-world-model-from-scratch 18`
