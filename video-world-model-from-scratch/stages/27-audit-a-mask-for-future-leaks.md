# Stage 27: Audit a mask for future leaks

**Edit:** `masks.py` → `leaks`

## Context

A leak trains beautifully and fails at generation, when the future does not exist. Run this audit on every mask you build.

## Your task

In masks.py, write leaks(): every (i, j) the mask allows where key j is from a later frame than query i.

## Example edit

```python
return [(i, j) for i in range(n) for j in range(n)
        if mask[i][j] and positions[j][0] > positions[i][0]]
```

## Predict

> Does full attention over one frame leak?

## Check

```bash
forja test video-world-model-from-scratch --stage 27
```

Next: `forja stage video-world-model-from-scratch 28`
