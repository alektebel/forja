# Stage 3: The exact top k

**Edit:** `exact.py` → `scan`

## Context

Brute force scores the query against every vector and keeps the best. It is slow, and it is right: every faster index in this course is measured against it.

## Your task

vectors is a dict {key: vector}. Return the k best rows (key, score(query, vector)), best first. Equal scores keep the order the vectors were added. k larger than the dict returns all.

## Example

```python
>>> scan((1.0, 0.0), {'a': (0.0, 1.0), 'b': (1.0, 0.0)}, 1, dot)
[('b', 1.0)]
```

## Predict

> Two vectors tie at the top score: which comes first, and why must it be the same every run?

## Check

```bash
forja test vector-index-from-scratch --stage 3
```

Next: `forja stage vector-index-from-scratch 4`
