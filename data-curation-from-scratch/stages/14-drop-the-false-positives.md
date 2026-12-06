# Stage 14: Drop the false positives

**Edit:** `lsh.py` → `verify_pairs`

## Context

LSH has false positives: some candidates are below the threshold. Removing documents on a candidate alone deletes good data, so verify with exact Jaccard.

## Your task

In lsh.py, write verify_pairs(pairs, shingle_sets, threshold): keep the pairs whose Jaccard is >= threshold, in input order.

## Example edit

```python
if jaccard(shingle_sets[a], shingle_sets[b]) >= threshold
```

## Predict

> Is a pair exactly at the threshold kept?

## Check

```bash
forja test data-curation-from-scratch --stage 14
```

Next: `forja stage data-curation-from-scratch 15`
