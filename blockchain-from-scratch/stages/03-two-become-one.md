# Stage 3: Two become one

**Edit:** `hashes.py` → `level_up`

## Context

A block will hold a thousand payments, and one fingerprint must stand for all of them. You could put all into one digest. But with a tree you can later prove that one payment is in it.

## Your task

Return the row above `ids`: digest([left, right]) for the first two, for the next two, and so on. If the last one has no partner, it goes up as it is.

## Example

```python
>>> row = level_up(["a", "b", "c"])
>>> row == [digest(["a", "b"]), "c"]
True
```

## Predict

> A row has 1000 fingerprints. How many are in the row above, and in the one above that?

## Check

```bash
forja test blockchain-from-scratch --stage 3
```

Next: `forja stage blockchain-from-scratch 4`
