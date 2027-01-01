# Stage 7: A smoothed idf

**Edit:** `text.py` → `smooth_idf`

## Context

Inverse document frequency weights rare words up. log(n / df) is 0 for a word in every document, and some variants go negative: containing the word would push a chunk down.

## Your task

Return {term: ln((n + 1) / (df + 1)) + 1} for each term of df, n being the number of documents.

## Example

```python
>>> round(smooth_idf({'x': 1}, 1)['x'], 3)
1.0
```

## Predict

> n = 9: which is larger, the idf of a term in 1 document or in 9?

## Check

```bash
forja test rag-from-scratch --stage 7
```

Next: `forja stage rag-from-scratch 8`
