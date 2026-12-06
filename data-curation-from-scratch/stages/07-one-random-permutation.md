# Stage 7: One random permutation

**Edit:** `minhash.py` → `permute`

## Context

A random permutation of all 64-bit values is too big to store. A universal hash (a*x + b) mod p acts like one. params() supplies seeded (a, b) pairs.

## Your task

In minhash.py, write permute(x, a, b): (a*x + b) % PRIME.

## Example edit

```python
return (a * x + b) % PRIME
```

## Predict

> Does Python need special care for a*x overflowing 64 bits?

## Check

```bash
forja test data-curation-from-scratch --stage 7
```

Next: `forja stage data-curation-from-scratch 8`
