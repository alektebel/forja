# Stage 4: Word shingles

**Edit:** `shingles.py` → `shingles`

## Context

Near-duplicates differ by a few words, so whole-document hashes miss them. Shingles (overlapping runs of k words) turn a document into a set whose overlap measures similarity.

## Your task

In shingles.py, write shingles(text, k): the set of k-word tuples of the normalized words. An empty text has none; a text shorter than k words is one shingle of all its words.

## Example edit

```python
{tuple(words[i:i + k]) for i in range(len(words) - k + 1)}
```

## Predict

> How many 3-shingles does a 6-word text have?

## Check

```bash
forja test data-curation-from-scratch --stage 4
```

Next: `forja stage data-curation-from-scratch 5`
