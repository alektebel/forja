# Stage 25: Temporal attention: same place

**Edit:** `masks.py` → `temporal_mask`

## Context

The second half: each place attends to itself across time.

## Your task

In masks.py, write temporal_mask(): True when two tokens share (row, col).

## Example edit

```python
return [[p[1:] == q[1:] for q in positions] for p in positions]
```

## Predict

> Does a token in temporal attention see its left neighbour?

## Check

```bash
forja test video-world-model-from-scratch --stage 25
```

Next: `forja stage video-world-model-from-scratch 26`
