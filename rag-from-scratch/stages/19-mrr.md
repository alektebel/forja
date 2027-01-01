# Stage 19: MRR

**Edit:** `evaluate.py` → `mean_reciprocal_rank`

## Context

Recall@k says whether the answer is in the top k; not how high. A reranker moves it up: MRR sees that.

## Your task

For each item, the rank of the first hit in the first k ids of retrieve(item['q'], k); add 1 / rank, or 0 if none. Return the mean over all items.

## Example

```python
>>> chunks = {'x': {'doc': 'd', 'start': 0, 'end': 5}, 'y': {'doc': 'e', 'start': 0, 'end': 5}}
>>> mean_reciprocal_rank(lambda q, k: ['y', 'x'], [{'q': '?', 'gold': {'doc': 'd', 'start': 0, 'end': 2}}], chunks, 2)
0.5
```

## Predict

> Three questions with hits at ranks 1, 2 and none: the MRR?

## Check

```bash
forja test rag-from-scratch --stage 19
```

Next: `forja stage rag-from-scratch 20`
