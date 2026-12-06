# Stage 8: A MinHash signature

**Edit:** `minhash.py` → `signature`

## Context

For one permutation, two sets share the same minimum with probability equal to their Jaccard similarity. A signature keeps the minimum under each of n permutations.

## Your task

In minhash.py, write signature(hashes, perms): a tuple with min(permute(h, a, b)) for each (a, b). An empty set's signature is PRIME everywhere.

## Example edit

```python
tuple(min(permute(h, a, b) for h in hashes) for a, b in perms)
```

## Predict

> Why return a tuple rather than a list?

## Check

```bash
forja test data-curation-from-scratch --stage 8
```

Next: `forja stage data-curation-from-scratch 9`
