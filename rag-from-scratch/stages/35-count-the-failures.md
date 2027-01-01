# Stage 35: Count the failures

**Edit:** `diagnose.py` → `tally`

## Context

Over a whole evaluation set, the counts per layer say where to work next: chunking, retrieval, reranking or the prompt.

## Your task

Return {layer: how many times it appears in diagnoses} for every layer of LAYERS, in that order, zeros included.

## Example

```python
>>> tally(['ok'])['ok']
1
```

## Predict

> Most failures are 'not retrieved'. Is a better prompt the fix?

## Check

```bash
forja test rag-from-scratch --stage 35
```

You finished the course.
