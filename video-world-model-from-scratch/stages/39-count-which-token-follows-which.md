# Stage 39: Count which token follows which

**Edit:** `vq.py` → `bigram_counts`

## Context

Once video is tokens, the next frame is next-token prediction. The smallest model that does it counts which token follows which.

## Your task

In vq.py, write bigram_counts(): {token: {next: count}} over adjacent pairs inside each sequence.

## Example edit

```python
row = counts.setdefault(a, {})
row[b] = row.get(b, 0) + 1
```

## Predict

> Does the last token of one clip predict the first of the next?

## Check

```bash
forja test video-world-model-from-scratch --stage 39
```

Next: `forja stage video-world-model-from-scratch 40`
