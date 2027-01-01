# Stage 24: Rerank the candidates

**Edit:** `rerank.py` → `rerank`

## Context

Retrieve deep, rerank few: the reranker scores the candidates retrieval found, and keeps the best k. It cannot find what retrieval missed.

## Your task

Return [(id, rerank_score(query, texts[id]))] for the candidate ids, best first, equal scores in candidate order, cut to k.

## Example

```python
>>> rerank('brake pads', ['a', 'b'], {'a': 'Pads.', 'b': 'Brake pads.'}, 1)
[('b', 2.0)]
```

## Predict

> Retrieval found the answer at rank 15 of 20. Can reranking fix recall@3? Could it at rank 25?

## Check

```bash
forja test rag-from-scratch --stage 24
```

Next: `forja stage rag-from-scratch 25`
