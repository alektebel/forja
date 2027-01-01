# Stage 23: One score per pair

**Edit:** `rerank.py` → `rerank_score`

## Context

Pointwise: one score for one (question, candidate) pair. A cross-encoder would run a transformer over both texts; this stand-in adds the two signals.

## Your task

Tokenize both texts; return coverage + bigram_share.

## Example

```python
>>> rerank_score('brake pads', 'Brake pads.')
2.0
```

## Predict

> What is the highest score possible?

## Check

```bash
forja test rag-from-scratch --stage 23
```

Next: `forja stage rag-from-scratch 24`
