# Stage 15: Lloyd's iterations

**Edit:** `kmeans.py` → `kmeans`

## Context

Now the whole of k-means: start from k-means++, then assign and update until nothing changes.

## Your task

Raise ValueError unless 1 <= k <= len(vectors). Start with plus_plus(vectors, k, random.Random(seed)) and label each vector with its nearest. Up to iters times: update, relabel, stop when labels do not change. Return (centroids, labels).

## Example

```python
>>> kmeans([(0.0,), (0.2,), (9.0,)], 2, seed=1)[1]
[0, 0, 1]
```

## Predict

> Why must the same seed give the same partition?

## Check

```bash
forja test vector-index-from-scratch --stage 15
```

Next: `forja stage vector-index-from-scratch 16`
