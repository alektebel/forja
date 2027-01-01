# Stage 20: The chunking experiment

**Edit:** `evaluate.py` → `chunking_experiment`

## Context

Which chunk size and overlap? Measure: the same questions, the same TF-IDF, the same k; only the chunking changes, so a change in recall is the chunking's.

## Your task

For each (size, overlap): chunk every document (documents is {doc_id: text}), build_index, retrieve with search's ids. Return rows {'size', 'overlap', 'chunks': how many, 'recall': recall_at_k}.

## Example

```python
>>> rows = chunking_experiment({'d': 'abc def'}, [{'q': 'def', 'gold': {'doc': 'd', 'start': 4, 'end': 7}}], [(7, 0)], 1)
>>> rows[0]['chunks'], rows[0]['recall']
(1, 1.0)
```

## Predict

> Whole documents as chunks give the best recall. Why not use them?

## Check

```bash
forja test rag-from-scratch --stage 20
```

Next: `forja stage rag-from-scratch 21`
