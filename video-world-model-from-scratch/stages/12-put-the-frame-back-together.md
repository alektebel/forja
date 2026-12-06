# Stage 12: Put the frame back together

**Edit:** `patch.py` → `unpatchify`

## Context

The model's output tokens become a frame again. If unpatchify does not invert patchify exactly, every generated frame is scrambled in a pattern that looks like a model bug.

## Your task

In patch.py, write unpatchify(tokens, h, w, p). Raise ValueError if there are not (h/p)*(w/p) tokens.

## Example edit

```python
c = len(tokens[0]) // (p * p)
```

## Predict

> What is the channel count, given a token's length and p?

## Check

```bash
forja test video-world-model-from-scratch --stage 12
```

Next: `forja stage video-world-model-from-scratch 13`
