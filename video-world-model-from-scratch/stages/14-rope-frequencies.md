# Stage 14: RoPE frequencies

**Edit:** `rope.py` → `rope_angles`

## Context

RoPE encodes position by rotating pairs of dimensions. Low dimensions spin fast, high ones slowly, so near and far offsets both stay visible.

## Your task

In rope.py, write rope_angles(): pos * base ** (-2i / dim) for i in range(dim // 2). Raise ValueError for odd dim.

## Example edit

```python
return [pos * base ** (-2 * i / dim) for i in range(dim // 2)]
```

## Predict

> For dim 4, what are the two frequencies?

## Check

```bash
forja test video-world-model-from-scratch --stage 14
```

Next: `forja stage video-world-model-from-scratch 15`
