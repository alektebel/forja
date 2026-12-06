# Data Curation From Scratch

The dataset before the trainer: exact and MinHash/LSH dedup, benchmark contamination, quality rules, an exact token mixture, and a verifier that filters synthetic reasoning traces.

**29 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke data-curation-from-scratch
```

## Your first stage

A crawler sees the same page with different case, spacing and full-width characters. Comparing raw bytes misses those copies.

In normalize.py, write normalize(): NFKC-normalize, lowercase, split on whitespace and join with single spaces. Keep punctuation.

```python
return " ".join(unicodedata.normalize("NFKC", text).lower().split())
```

Predict: Do 'Hello  World' and 'hello world' normalize to the same string?

```bash
forja guide data-curation-from-scratch 1
forja test data-curation-from-scratch --stage 1
```
