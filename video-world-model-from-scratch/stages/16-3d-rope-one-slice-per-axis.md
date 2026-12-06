# Stage 16: 3D RoPE: one slice per axis

**Edit:** `rope.py` → `rope_3d`

## Context

A video token has three coordinates. 3D RoPE cuts the head into three slices and rotates each by its own axis: time, row, column.

## Your task

In rope.py, write rope_3d(vec, pos, split): rotate slice k (length split[k]) with rope_angles(pos[k], split[k]). Raise ValueError unless the split covers the vector.

## Example edit

```python
out += rotate(vec[start:start + d], rope_angles(p, d))
start += d
```

## Predict

> Which slice changes when only the time step changes?

## Check

```bash
forja test video-world-model-from-scratch --stage 16
```

Next: `forja stage video-world-model-from-scratch 17`
