# Stage 16: Hybrid search

**Edit:** `fuse.py` → `hybrid_search`

## Context

Hybrid retrieval: the TF-IDF ranking and the BM25 ranking, each to some depth, fused by rank.

## Your task

Take the ids of search(index, query, depth) and of bm25_search(index, query, depth); return the first k rows of rrf of the two lists, in that order.

## Example

```python
>>> index = build_index([{'id': 'a', 'text': 'chain'}, {'id': 'b', 'text': 'frame'}])
>>> [cid for cid, _ in hybrid_search(index, 'chain', 1)]
['a']
```

## Predict

> depth = 1: can a chunk that both retrievers rank second come back?

## Check

```bash
forja test rag-from-scratch --stage 16
```

Next: `forja stage rag-from-scratch 17`
