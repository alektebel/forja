# Stage 6: In how many documents

**Edit:** `text.py` → `document_frequency`

## Context

A word in every chunk says nothing about any of them; a rare word says a lot. The first count is in how many documents each word appears.

## Your task

Return {term: the number of token lists that contain it}. A term repeated in one list counts once.

## Example

```python
>>> document_frequency([['a', 'a'], ['a', 'b']])
{'a': 2, 'b': 1}
```

## Predict

> 'chain' appears 8 times in one chunk and nowhere else. Its document frequency?

## Check

```bash
forja test rag-from-scratch --stage 6
```

Next: `forja stage rag-from-scratch 7`
