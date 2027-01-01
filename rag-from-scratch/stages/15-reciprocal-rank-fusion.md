# Stage 15: Reciprocal rank fusion

**Edit:** `fuse.py` → `rrf`

## Context

Two retrievers, two scales: a cosine below 1, a BM25 score of 12. Added, BM25 decides everything. Fusing by rank ignores the scales.

## Your task

Each list gives each id 1 / (c + rank), ranks from 1. Return [(id, summed score)], best first; ties keep the order ids were first met, list by list.

## Example

```python
>>> rrf([['a', 'b'], ['b']], c=0)
[('b', 1.5), ('a', 1.0)]
```

## Predict

> An id first in one list and absent from the other, or third in both: which wins with c = 60?

## Check

```bash
forja test rag-from-scratch --stage 15
```

Next: `forja stage rag-from-scratch 16`
