# Stage 11: Candidate pairs from matching bands

**Edit:** `lsh.py` → `candidates`

## Context

Documents that share a band land in the same bucket. The bucket key must include the band index, or equal rows in different positions collide by accident.

## Your task

In lsh.py, write candidates(signatures, b): sorted (smaller id, larger id) pairs that share at least one (band index, band) bucket.

## Example edit

```python
buckets.setdefault((index, band), []).append(doc_id)
```

## Predict

> Should (1, 2) in band 0 match (1, 2) in band 1?

## Check

```bash
forja test data-curation-from-scratch --stage 11
```

Next: `forja stage data-curation-from-scratch 12`
