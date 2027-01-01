# Stage 22: Words in the right order

**Edit:** `rerank.py` → `bigram_share`

## Context

A bag of words cannot tell 'brake pads' from 'pads, brake'. Pairs of neighbouring words can: the order the question uses.

## Your task

Take the content words of each, in order. Return the share of the query's adjacent pairs that are also adjacent pairs of the doc; 0.0 if the query has no pair.

## Example

```python
>>> bigram_share(['brake', 'pads'], ['new', 'brake', 'pads'])
1.0
```

## Predict

> 'when are brake pads replaced' against 'pads for the brake': what share?

## Check

```bash
forja test rag-from-scratch --stage 22
```

Next: `forja stage rag-from-scratch 23`
