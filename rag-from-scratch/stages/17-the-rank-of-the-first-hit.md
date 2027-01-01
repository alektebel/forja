# Stage 17: The rank of the first hit

**Edit:** `evaluate.py` → `first_hit`

## Context

To measure a retriever, find where in its list the first chunk that holds the answer is.

## Your task

ranked_ids are chunk ids, best first; chunks_by_id maps id to chunk. Return the rank (from 1) of the first chunk that contains the gold span, or None.

## Example

```python
>>> chunks = {'x': {'doc': 'd', 'start': 0, 'end': 5}}
>>> first_hit(['x'], chunks, {'doc': 'd', 'start': 1, 'end': 3})
1
```

## Predict

> The answer straddles two chunks, both retrieved. What is first_hit?

## Check

```bash
forja test rag-from-scratch --stage 17
```

Next: `forja stage rag-from-scratch 18`
