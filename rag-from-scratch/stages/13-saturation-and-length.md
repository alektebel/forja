# Stage 13: Saturation and length

**Edit:** `bm25.py` → `bm25_term`

## Context

In BM25 a repeated word counts more, but never past a ceiling, and a long chunk needs more repeats for the same score.

## Your task

Return tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / avgdl)), with k1 = 1.5 and b = 0.75 by default.

## Example

```python
>>> bm25_term(2, 5, 10, k1=1.0, b=1.0)
1.6
```

## Predict

> tf = 1,000 in an average chunk: about how much, at most?

## Check

```bash
forja test rag-from-scratch --stage 13
```

Next: `forja stage rag-from-scratch 14`
