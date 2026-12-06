# Stage 6: A hash that survives a restart

**Edit:** `shingles.py` → `stable_hash`

## Context

MinHash needs every shingle as an integer. Python's hash() is salted per process, so signatures built with it change on restart and cannot be compared with yesterday's index.

## Your task

In shingles.py, write stable_hash(shingle): blake2b(digest_size=8) of the words joined by single spaces, read as a big-endian int.

## Example edit

```python
int.from_bytes(hashlib.blake2b(data, digest_size=8).digest(), "big")
```

## Predict

> What goes wrong if you use hash() and rebuild the index tomorrow?

## Check

```bash
forja test data-curation-from-scratch --stage 6
```

Next: `forja stage data-curation-from-scratch 7`
