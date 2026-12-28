# Stage 4: Up to the top

**Edit:** `hashes.py` → `merkle_root`

## Context

Row after row the tree gets smaller, until one fingerprint is left. It is called the Merkle root. If anybody changes one payment, it is another root.

## Your task

Go up from `ids` until one fingerprint is left, and return it.

## Example

```python
>>> merkle_root(["a"])
'a'
>>> merkle_root(["a", "b", "c"]) == digest([digest(["a", "b"]), "c"])
True
```

## Predict

> Does the root change if you only exchange two payments?

## Check

```bash
forja test blockchain-from-scratch --stage 4
```

Next: `forja stage blockchain-from-scratch 5`
