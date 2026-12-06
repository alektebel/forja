# Stage 13: Tokens with (t, row, col) positions

**Edit:** `patch.py` → `video_tokens`

## Context

A video is frames of tokens. Attention cannot tell them apart by list order, so every token carries (t, row, col) in patch units.

## Your task

In patch.py, write video_tokens(): patchify each frame, return (tokens, positions).

## Example edit

```python
tokens.append(tok)
positions.append((t, n // per_row, n % per_row))
```

## Predict

> What is the position of the first token of frame 1?

## Check

```bash
forja test video-world-model-from-scratch --stage 13
```

Next: `forja stage video-world-model-from-scratch 14`
