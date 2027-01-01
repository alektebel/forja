# Stage 10: Index the chunks

**Edit:** `index.py` → `build_index`

## Context

The exact index: every chunk as a TF-IDF vector, with the idf learned from the chunks themselves.

## Your task

Return {'tokens': {id: tokenize(text)}, 'idf': smooth_idf(document_frequency of those token lists, the number of chunks), 'vectors': {id: tf_idf(its tokens, idf)}}, in chunk order.

## Example

```python
>>> sorted(build_index([{'id': 'a#0', 'text': 'Hi there'}])['tokens']['a#0'])
['hi', 'there']
```

## Predict

> Is n the number of chunks or the number of documents, and does it matter?

## Check

```bash
forja test rag-from-scratch --stage 10
```

Next: `forja stage rag-from-scratch 11`
