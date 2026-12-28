# Stage 6: Believe nobody

**Edit:** `hashes.py` → `check_proof`

## Context

Whoever sends you the proof may lie. But you know the root, and to invent partners that lead to it, one would have to break SHA-256.

## Your task

Start with `id`. For each partner, make the digest of the two, in the right order. Return whether you end at `root`.

## Not in this stage

- A fingerprint from the middle of the tree passes this check as well. Bitcoin had trouble with that. Here nobody takes it for a payment.

## Example

```python
>>> root = merkle_root(["a", "b", "c"])
>>> check_proof("a", [("right", "b"), ("right", "c")], root)
True
>>> check_proof("x", [("right", "b"), ("right", "c")], root)
False
```

## Predict

> What is a correct proof if the tree has only one payment?

## Check

```bash
forja test blockchain-from-scratch --stage 6
```

Next: `forja stage blockchain-from-scratch 7`
