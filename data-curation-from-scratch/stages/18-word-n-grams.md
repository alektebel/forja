# Stage 18: Word n-grams

**Edit:** `contamination.py` → `ngrams`

## Context

Contamination means an evaluation item appears in the training data. The usual screen looks for long shared word n-grams.

## Your task

In contamination.py, write ngrams(text, n): the set of n-word tuples of normalized words. Fewer than n words gives an empty set.

## Example edit

```python
{tuple(words[i:i + n]) for i in range(len(words) - n + 1)}
```

## Predict

> Why must a short text not become one padded n-gram here?

## Check

```bash
forja test data-curation-from-scratch --stage 18
```

Next: `forja stage data-curation-from-scratch 19`
