# Stage 14: Rank with BM25

**Edit:** `bm25.py` → `bm25_search`

## Context

Now the ranking: each chunk scores the sum, over the question's words, of idf times the term score.

## Your task

Over index['tokens']: n, avgdl, document_frequency. For each chunk, sum bm25_idf * bm25_term over each distinct query word it contains (k1, b passed on). Return the k best (id, score), best first, ties in order.

## Example

```python
>>> index = build_index([{'id': 'a', 'text': 'chain chain'}, {'id': 'b', 'text': 'frame'}])
>>> bm25_search(index, 'chain', 2)[0][0]
'a'
```

## Predict

> The question says 'chain chain'. Does chain count twice?

## Check

```bash
forja test rag-from-scratch --stage 14
```

Next: `forja stage rag-from-scratch 15`
