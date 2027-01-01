# Stage 12: Move the centroids

**Edit:** `kmeans.py` → `update`

## Context

The other step of k-means moves each centroid to the mean of its vectors. A centroid can end up with no vectors, and the mean of nothing is 0 / 0.

## Your task

labels[i] is the centroid of vectors[i]. Return a new list of centroids (tuples): the mean of the vectors labelled j, or the old centroid j if none are.

## Example

```python
>>> update([(0.0,), (4.0,)], [1, 1], [(9.0,), (9.0,)])
[(9.0,), (2.0,)]
```

## Predict

> Centroid 2 has no vectors. What should its position be after the update?

## Check

```bash
forja test vector-index-from-scratch --stage 12
```

Next: `forja stage vector-index-from-scratch 13`
