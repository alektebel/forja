# Stage 4: Does this chunk hold the answer?

**Edit:** `chunks.py` → `contains`

## Context

The evaluation set gives each question's answer as a span {'doc', 'start', 'end'} in a document. A chunk helps only if it holds the whole answer.

## Your task

Return True if chunk is from gold's document and its start <= gold's start and gold's end <= its end.

## Example

```python
>>> contains({'doc': 'd', 'start': 0, 'end': 9}, {'doc': 'd', 'start': 4, 'end': 9})
True
```

## Predict

> A chunk holds the first half of the answer. Is it a hit?

## Check

```bash
forja test rag-from-scratch --stage 4
```

Next: `forja stage rag-from-scratch 5`
