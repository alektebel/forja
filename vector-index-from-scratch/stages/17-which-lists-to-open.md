# Stage 17: Which lists to open

**Edit:** `ivf.py` → `probe`

## Context

A query opens nprobe lists: the ones whose centroids are nearest to it. More lists find more, and cost more.

## Your task

Return the numbers of the nprobe centroids with the smallest squared_l2 to the query, nearest first; ties to the lower number. nprobe above the number of lists gives all. nprobe < 1: ValueError.

## Example

```python
>>> probe({'centroids': [(0.0,), (5.0,), (1.0,)], 'lists': []}, (2.0,), 2)
[2, 0]
```

## Predict

> Why is 'the first nprobe lists' wrong even when it passes a test with the query near list 0?

## Check

```bash
forja test vector-index-from-scratch --stage 17
```

Next: `forja stage vector-index-from-scratch 18`
