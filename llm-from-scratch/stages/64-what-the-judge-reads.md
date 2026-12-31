# Stage 64: What the judge reads

**Edit:** `judge.py` → `features`

## Context

Rules only see the form. FineWeb-Edu had a large model grade 460,000 pages, then trained a small judge on their embeddings. DCLM trained fastText, which reads words and pairs of words, to tell good answers from web pages. Ours reads like fastText.

## Your task

Return all words of the text, then all pairs of neighbours, each pair joined with one space.

## Example

```python
>>> features("not good at all")
['not', 'good', 'at', 'all', 'not good', 'good at', 'at all']
```

## Predict

> 'not good' and 'good not' have the same words. Why do the pairs help?

## Check

```bash
forja test llm-from-scratch --stage 64
```

Next: `forja stage llm-from-scratch 65`
