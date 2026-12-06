# Stage 1: Normalize before you compare

**Edit:** `normalize.py` → `normalize`

## Context

A crawler sees the same page with different case, spacing and full-width characters. Comparing raw bytes misses those copies.

## Your task

In normalize.py, write normalize(): NFKC-normalize, lowercase, split on whitespace and join with single spaces. Keep punctuation.

## Example edit

```python
return " ".join(unicodedata.normalize("NFKC", text).lower().split())
```

## Predict

> Do 'Hello  World' and 'hello world' normalize to the same string?

## Check

```bash
forja test data-curation-from-scratch --stage 1
```

Next: `forja stage data-curation-from-scratch 2`
