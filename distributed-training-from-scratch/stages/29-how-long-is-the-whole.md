# Stage 29: How long is the whole?

**Edit:** `shards.py` → `clip`

## Context

Before each step, a gradient that is too long is made shorter. But now nobody sees the whole gradient. If each one measured only its own piece, the pieces would no longer fit together.

## Your task

Return your piece, made shorter so that the whole gradient has at most the length `limit`. The length is the square root of the sum of all squares, over all machines. A short gradient stays as it is.

## Example

```python
>>> pieces = Each([np.array([3.0]), np.array([4.0])])
>>> [piece.round(2).tolist() for piece in Cluster(2).run(clip, pieces, 1.0)]
[[0.6], [0.8]]
>>> Cluster(2).run(clip, pieces, 100.0)
[array([3.]), array([4.])]
```

## Predict

> Each machine clips its own piece to 1. How long can the whole then be with 100 machines?

## Check

```bash
forja test distributed-training-from-scratch --stage 29
```

Next: `forja stage distributed-training-from-scratch 30`
