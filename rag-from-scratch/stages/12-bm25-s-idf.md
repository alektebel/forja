# Stage 12: BM25's idf

**Edit:** `bm25.py` → `bm25_idf`

## Context

BM25 ranks by words too, with its own idf. The classic ln((n - df + 0.5) / (df + 0.5)) is negative for a word in most documents.

## Your task

Return ln(1 + (n - df + 0.5) / (df + 0.5)), the form Lucene uses.

## Example

```python
>>> round(bm25_idf(5, 10), 3)
0.693
```

## Predict

> A term in all 10 of 10 documents: the classic idf, and this one?

## Check

```bash
forja test rag-from-scratch --stage 12
```

Next: `forja stage rag-from-scratch 13`
