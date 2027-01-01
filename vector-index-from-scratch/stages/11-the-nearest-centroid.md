# Stage 11: The nearest centroid

**Edit:** `kmeans.py` → `nearest`

## Context

Each step of k-means gives every vector to its nearest centroid (the centre of a group). Ties must go the same way every run.

## Your task

Return the index of the centroid with the smallest squared_l2 to v. On a tie, the lowest index.

## Example

```python
>>> nearest((1.0, 1.0), [(5.0, 5.0), (0.0, 1.0)])
1
```

## Predict

> v is (0, 0); centroids (1, 0) and (-1, 0). Which index?

## Check

```bash
forja test vector-index-from-scratch --stage 11
```

Next: `forja stage vector-index-from-scratch 12`
