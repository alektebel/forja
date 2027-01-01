# Stage 8: A TF-IDF vector

**Edit:** `text.py` → `tf_idf`

## Context

A chunk becomes a sparse vector {term: weight}. Repeats count, but dampened: saying 'chain' eight times does not make a chunk eight times about chains.

## Your task

Count the tokens that idf knows. Weight each (1 + ln(count)) * idf[term]. Scale the vector to length 1 (leave an empty one empty). Return the dict.

## Example

```python
>>> tf_idf(['x', 'x', 'y'], {'x': 1.0})
{'x': 1.0}
```

## Predict

> Why scale every vector to length 1?

## Check

```bash
forja test rag-from-scratch --stage 8
```

Next: `forja stage rag-from-scratch 9`
