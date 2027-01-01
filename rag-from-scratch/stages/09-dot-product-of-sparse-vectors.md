# Stage 9: Dot product of sparse vectors

**Edit:** `text.py` → `sparse_dot`

## Context

Sparse vectors store only their non-zero terms. Their dot product is a sum over the terms they share; for unit vectors it is the cosine.

## Your task

Return the sum of a[t] * b[t] over the terms t in both.

## Example

```python
>>> sparse_dot({'x': 0.5, 'y': 1.0}, {'y': 2.0})
2.0
```

## Predict

> One vector has 3 terms, the other 3,000. Which should you loop over?

## Check

```bash
forja test rag-from-scratch --stage 9
```

Next: `forja stage rag-from-scratch 10`
