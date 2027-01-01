# Stage 1: Score two vectors

**Edit:** `exact.py` → `dot`

## Context

A vector search compares a query with stored vectors thousands of times. The comparison is the dot product: multiply the numbers pairwise and add them up.

## Your task

Return the dot product of a and b. If they have different lengths, raise ValueError.

## Example

```python
>>> dot((1.0, 2.0), (3.0, 4.0))
11.0
```

## Predict

> zip((1, 0), (1, 0, 5)) gives how many pairs?

## Check

```bash
forja test vector-index-from-scratch --stage 1
```

Next: `forja stage vector-index-from-scratch 2`
