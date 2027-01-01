# Stage 13: A weighted draw

**Edit:** `kmeans.py` → `weighted_pick`

## Context

k-means++ picks each new centroid at random, far points more likely. Drawing by weight: a uniform u in [0, 1) falls somewhere along the running total of the weights.

## Your task

Return the first index whose running total of weights is greater than u * sum(weights). A weight of 0 is then never picked. If none is, return the last index.

## Example

```python
>>> weighted_pick([1.0, 1.0, 2.0], 0.6)
2
```

## Predict

> weights [3, 1], u = 0.5: which index?

## Check

```bash
forja test vector-index-from-scratch --stage 13
```

Next: `forja stage vector-index-from-scratch 14`
