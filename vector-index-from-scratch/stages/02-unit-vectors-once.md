# Stage 2: Unit vectors, once

**Edit:** `exact.py` → `normalize`

## Context

Cosine similarity divides the dot product by both lengths: a square root per stored vector, per query. If every vector is scaled to length 1 when it is stored, the dot product is the cosine.

## Your task

Return v scaled to length 1, as a tuple. A vector of zeros has no direction: return it unchanged, with no division by zero.

## Example

```python
>>> normalize((0.0, 5.0))
(0.0, 1.0)
```

## Predict

> What is normalize((1.0, 1.0))?

## Check

```bash
forja test vector-index-from-scratch --stage 2
```

Next: `forja stage vector-index-from-scratch 3`
