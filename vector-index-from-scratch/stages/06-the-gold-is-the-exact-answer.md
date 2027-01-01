# Stage 6: The gold is the exact answer

**Edit:** `exact.py` → `exact_gold`

## Context

For an approximate index the question is narrower: how much of the exact answer did it keep? The gold is then the exact top k of each query.

## Your task

Return one list per query: the keys of scan(query, vectors, k, score), without scores.

## Example

```python
>>> exact_gold({'a': (1.0,), 'b': (2.0,)}, [(1.0,)], 1, dot)
[['b']]
```

## Predict

> An approximate index returns the exact top 10 for a query. What is its recall against this gold?

## Check

```bash
forja test vector-index-from-scratch --stage 6
```

Next: `forja stage vector-index-from-scratch 7`
