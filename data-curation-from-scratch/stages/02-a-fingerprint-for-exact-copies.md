# Stage 2: A fingerprint for exact copies

**Edit:** `normalize.py` → `fingerprint`

## Context

An exact-duplicate filter compares fingerprints, not whole documents. The fingerprint must be taken after normalization, or case and spacing changes defeat it.

## Your task

In normalize.py, write fingerprint(): the sha256 hex digest of normalize(text) encoded as UTF-8.

## Example edit

```python
return hashlib.sha256(normalize(text).encode("utf-8")).hexdigest()
```

## Predict

> Why hash the normalized text rather than the raw text?

## Check

```bash
forja test data-curation-from-scratch --stage 2
```

Next: `forja stage data-curation-from-scratch 3`
