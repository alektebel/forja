# Stage 3: Chunks of whole sentences

**Edit:** `chunks.py` → `sentence_chunks`

## Context

Fixed windows cut sentences, and answers, in two. Packing whole sentences keeps them whole. sentence_spans(text) is given: the (start, end) of each sentence.

## Your task

Go through the sentence spans in order. Add a sentence to the current chunk if the chunk would then span at most max_chars (from its start to the sentence's end); else start a new chunk. Return dicts as in chunk_document.

## Example

```python
>>> [c['text'] for c in sentence_chunks('d', 'One. Two. Three three.', 10)]
['One. Two.', 'Three three.']
```

## Predict

> A sentence of 300 characters and max_chars 200: what happens to it?

## Check

```bash
forja test rag-from-scratch --stage 3
```

Next: `forja stage rag-from-scratch 4`
