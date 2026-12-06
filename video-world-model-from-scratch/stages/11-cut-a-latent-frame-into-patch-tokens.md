# Stage 11: Cut a latent frame into patch tokens

**Edit:** `patch.py` → `patchify`

## Context

A DiT does not see pixels. It cuts the latent frame into p x p patches and flattens each one into a token.

## Your task

In patch.py, write patchify(): patches in row-major order, each token its pixels row by row with each pixel's channels kept together. Raise ValueError if p does not divide H and W.

## Example edit

```python
for i in range(0, h, p):
    for j in range(0, w, p):
        tok = []
        for di in range(p):
            for dj in range(p):
                tok.extend(frame[i + di][j + dj])
```

## Predict

> How many tokens does a 4 x 6 frame make with p = 2?

## Check

```bash
forja test video-world-model-from-scratch --stage 11
```

Next: `forja stage video-world-model-from-scratch 12`
