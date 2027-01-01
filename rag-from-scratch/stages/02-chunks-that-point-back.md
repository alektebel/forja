# Stage 2: Chunks that point back

**Edit:** `chunks.py` → `chunk_document`

## Context

A chunk that cannot point back at its source cannot be cited. Each chunk keeps its document and its offsets, so text[start:end] is exactly its text.

## Your task

Return one dict per window of spans(len(text), size, overlap): {'id': doc_id + '#' + its number from 0, 'doc': doc_id, 'start', 'end', 'text': text[start:end]}.

## Example

```python
>>> [c['id'] for c in chunk_document('faq', 'abcdefgh', 5, 0)]
['faq#0', 'faq#1']
```

## Predict

> Why must the text not be stripped of its spaces?

## Check

```bash
forja test rag-from-scratch --stage 2
```

Next: `forja stage rag-from-scratch 3`
