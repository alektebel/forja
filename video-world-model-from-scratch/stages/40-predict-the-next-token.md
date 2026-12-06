# Stage 40: Predict the next token

**Edit:** `vq.py` → `predict_next`

## Context

Prediction is the most frequent follower. A token never seen gets no guess.

## Your task

In vq.py, write predict_next(): the most common next token, ties to the smallest, None if unseen.

## Example edit

```python
return min(row, key=lambda b: (-row[b], b))
```

## Predict

> Counts 4 -> 2 and 5 -> 2. Which wins?

## Check

```bash
forja test video-world-model-from-scratch --stage 40
```

Next: `forja stage video-world-model-from-scratch 41`
