# Stage 3: Keep the first exact copy

**Edit:** `normalize.py` → `exact_dedup`

## Context

With fingerprints, exact dedup is one pass over the corpus: the first copy of each fingerprint survives and every later copy points at it.

## Your task

In normalize.py, write exact_dedup(docs) returning (kept ids in input order, {dropped id: kept id}). The survivor is the first in input order, not the smallest id.

## Example edit

```python
if key in first: dropped[doc_id] = first[key]
```

## Predict

> In the provided corpus, which document is an exact copy of d01?

## Check

```bash
forja test data-curation-from-scratch --stage 3
```

Next: `forja stage data-curation-from-scratch 4`
