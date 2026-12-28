# Stage 10: A road with no way back

**Edit:** `keys.py` → `times`

## Context

Your secret is a number, and your public key is that number times G. To get there you need a few hundred additions. To go back, all computers on earth would need longer than the universe is old.

## Your task

Return number * point. Adding one by one would never end, so double: 13 * p is 8 * p + 4 * p + p. 0 * p is None.

## Example

```python
>>> times(3, G) == add(add(G, G), G)
True
>>> times(0, G) is None
True
```

## Predict

> How many additions and doublings do you need for a number with 256 bits, at most?

## Check

```bash
forja test blockchain-from-scratch --stage 10
```

Next: `forja stage blockchain-from-scratch 11`
