# Stage 20: Word statistics

**Edit:** `quality.py` → `word_stats`

## Context

Cheap rule-based filters catch boilerplate before any model sees it. They start from simple word statistics.

## Your task

In quality.py, write word_stats(text): words, mean word length and symbol ratio (# and ... per word) as Fractions; zeros when there are no words.

## Example edit

```python
Fraction(sum(len(w) for w in words), len(words))
```

## Predict

> What is the mean word length of 'ab abcd'?

## Check

```bash
forja test data-curation-from-scratch --stage 20
```

Next: `forja stage data-curation-from-scratch 21`
