# Stage 19: What IVF costs in memory

**Edit:** `ivf.py` → `ivf_bytes`

## Context

An index is also bytes. Count them as C would store them: 4 bytes a float (float32), 4 bytes an id. FLOAT_BYTES and ID_BYTES are in measure.py.

## Your task

Return bytes per vector: the vector (dim floats), its id in a list, plus its share of the centroids (all centroid floats divided by the number of vectors).

## Example

```python
>>> ivf_bytes({'centroids': [(0.0, 0.0)], 'lists': [['a', 'b', 'c', 'd']]}, 2)
14.0
```

## Predict

> 1,000 vectors of 16 floats in 16 lists: how many bytes a vector?

## Check

```bash
forja test vector-index-from-scratch --stage 19
```

Next: `forja stage vector-index-from-scratch 20`
