# Stage 18: Recall at k, end to end

**Edit:** `evaluate.py` → `recall_at_k`

## Context

End-to-end recall@k: for how many questions does the answer reach the top k? Each item is {'q', 'gold', ...}; retrieve(question, k) returns chunk ids.

## Your task

Call retrieve(item['q'], k) for each item and keep only its first k ids. Return the share of items whose first_hit is not None.

## Example

```python
>>> chunks = {'x': {'doc': 'd', 'start': 0, 'end': 5}}
>>> recall_at_k(lambda q, k: ['x'], [{'q': '?', 'gold': {'doc': 'd', 'start': 0, 'end': 2}}], chunks, 1)
1.0
```

## Predict

> A retriever returns 10 ids when asked for 3. Which of them count?

## Check

```bash
forja test rag-from-scratch --stage 18
```

Next: `forja stage rag-from-scratch 19`
