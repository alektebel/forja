# Stage 14: k-means++

**Edit:** `kmeans.py` → `plus_plus`

## Context

k random starting centroids can land two in one group and none in another. k-means++ draws each next centroid with probability proportional to its squared distance from the nearest one chosen.

## Your task

First centroid: vectors[rng.randrange(len(vectors))]. Then, until there are k: each vector's weight is its smallest squared_l2 to the chosen ones; add vectors[weighted_pick(weights, rng.random())]. Return tuples.

## Example

```python
>>> import random
>>> plus_plus([(0.0,), (5.0,)], 2, random.Random(0))
[(5.0,), (0.0,)]
```

## Predict

> A vector already chosen: what weight does it get, and can it be drawn again?

## Check

```bash
forja test vector-index-from-scratch --stage 14
```

Next: `forja stage vector-index-from-scratch 15`
