# Stage 5: A short proof

**Edit:** `hashes.py` → `proof`

## Context

Your phone cannot keep all payments. It keeps only the roots, and asks: is my payment in there? Ten fingerprints are enough to prove it for a thousand payments.

## Your task

Return the partners on the way from ids[index] to the root, from the bottom up. Each is ("left" or "right", fingerprint): on which side the partner stands. In a row where there is no partner, add nothing.

## Example

```python
>>> proof(["a", "b", "c"], 0)
[('right', 'b'), ('right', 'c')]
>>> proof(["a", "b", "c"], 2) == [("left", digest(["a", "b"]))]
True
```

## Predict

> How many partners do you need for a million payments?

## Check

```bash
forja test blockchain-from-scratch --stage 5
```

Next: `forja stage blockchain-from-scratch 6`
