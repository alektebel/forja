# Stage 17: Near-duplicate removal, end to end

**Edit:** `clusters.py` → `dedup`

## Context

Now the pipeline: shingle, sign, band, verify, cluster, and keep the first document of each cluster in input order.

## Your task

In clusters.py, write dedup(docs, threshold, num_perm, k) returning (kept ids in input order, {dropped: survivor}). Use choose_bands for b.

## Example edit

```python
b, _ = choose_bands(num_perm, threshold)
```

## Predict

> Which corpus document is similar in topic but must survive?

## Check

```bash
forja test data-curation-from-scratch --stage 17
```

Next: `forja stage data-curation-from-scratch 18`
