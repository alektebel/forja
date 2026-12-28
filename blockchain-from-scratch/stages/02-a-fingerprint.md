# Stage 2: A fingerprint

**Edit:** `hashes.py` → `digest`

## Context

Comparing two books word by word takes long. A fingerprint is short, and it changes completely if one letter changes. Nobody has ever found two texts with the same SHA-256 fingerprint.

## Your task

Return the SHA-256 fingerprint of encode(value) as text: 64 hexadecimal digits. sha256 is imported.

## Example

```python
>>> digest("pay 10")[:8]
'24853470'
>>> digest("pay 11")[:8]
'a684f6d1'
```

## Predict

> How many different fingerprints with 64 hexadecimal digits are there?

## Check

```bash
forja test blockchain-from-scratch --stage 2
```

Next: `forja stage blockchain-from-scratch 3`
