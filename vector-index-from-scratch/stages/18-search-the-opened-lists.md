# Stage 18: Search the opened lists

**Edit:** `ivf.py` → `ivf_search`

## Context

The search scores only the vectors of the opened lists. One ranking over all of them, not the best of each list one after the other.

## Your task

Collect {key: vectors[key]} for the keys of the lists probe gives, and return scan of the query over them, with k and score.

## Example

```python
>>> ivf = {'centroids': [(0.0,), (9.0,)], 'lists': [['a'], ['b']]}
>>> ivf_search(ivf, {'a': (1.0,), 'b': (8.0,)}, (7.0,), 1, 1, dot)
[('b', 56.0)]
```

## Predict

> nprobe = 1 opens list 0 with 30 vectors: how many scores does the search compute?

## Check

```bash
forja test vector-index-from-scratch --stage 18
```

Next: `forja stage vector-index-from-scratch 19`
