# Stage 16: Build the inverted lists

**Edit:** `ivf.py` → `build_ivf`

## Context

IVF (the inverted-file index of FAISS) cuts the vectors into nlist groups with k-means and keeps one list of keys per group. A search will open only a few lists.

## Your task

Run kmeans on the vectors (in insertion order) with nlist and seed. Return {'centroids': the centroids, 'lists': one list per centroid, holding the keys labelled with it, in insertion order}.

## Example

```python
>>> build_ivf({'a': (0.0,), 'b': (9.0,)}, 2, seed=0)['lists']
[['b'], ['a']]
```

## Predict

> Each key appears in how many lists?

## Check

```bash
forja test vector-index-from-scratch --stage 16
```

Next: `forja stage vector-index-from-scratch 17`
