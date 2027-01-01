# Stage 11: Search the index

**Edit:** `index.py` → `search`

## Context

Brute force: the question becomes a vector with the same idf, and every chunk is scored against it. It is the baseline every other retriever is compared with.

## Your task

Make the query's tf_idf(tokenize(query), index['idf']). Return the k best (id, sparse_dot) rows, best first; equal scores keep insertion order.

## Example

```python
>>> index = build_index([{'id': 'a#0', 'text': 'frames'}, {'id': 'b#0', 'text': 'chains'}])
>>> [cid for cid, _ in search(index, 'Chains!', 1)]
['b#0']
```

## Predict

> A question whose words are in no chunk: what comes back?

## Check

```bash
forja test rag-from-scratch --stage 11
```

Next: `forja stage rag-from-scratch 12`
