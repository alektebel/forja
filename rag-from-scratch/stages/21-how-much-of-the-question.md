# Stage 21: How much of the question

**Edit:** `rerank.py` → `coverage`

## Context

A reranker reads the question and one candidate together. Its first signal: how many of the question's content words (not STOPWORDS; content() is given) the candidate has.

## Your task

Return the share of the distinct content words of query_tokens that appear in doc_tokens; 0.0 if the query has none.

## Example

```python
>>> coverage(['the', 'chain', 'price'], ['chain'])
0.5
```

## Predict

> 'How long is the warranty?' against a chunk that says 'warranty': what coverage?

## Check

```bash
forja test rag-from-scratch --stage 21
```

Next: `forja stage rag-from-scratch 22`
