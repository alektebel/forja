# Stage 34: Pin anchor frames

**Edit:** `conditioning.py` → `apply_anchors`

## Context

Anchor (goal) conditioning places real frames in the sequence as waypoints, fully clean, so generation has to pass through them instead of wandering.

## Your task

In conditioning.py, write apply_anchors(sequence, levels, anchors): copies, each anchor frame placed at its index with level 1.0. IndexError outside the sequence; do not change the inputs.

## Example edit

```python
seq, lv = [list(f) for f in sequence], list(levels)
seq[i], lv[i] = list(frame), 1.0
```

## Predict

> In this course's convention, what level means clean?

## Check

```bash
forja test video-world-model-from-scratch --stage 34
```

Next: `forja stage video-world-model-from-scratch 35`
