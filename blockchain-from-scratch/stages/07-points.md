# Stage 7: Points

**Edit:** `keys.py` → `on_curve`

## Context

Who may spend your money? There is no bank to ask for a password. You need a secret that you can prove without showing it. It begins with points on a curve.

## Your task

Return whether point (x, y) is on the curve: y*y equals x*x*x + 7, modulo P. Both x and y must be from 0 to P - 1. P is a prime number with 78 digits.

## Example

```python
>>> on_curve(G)
True
>>> on_curve((1, 1))
False
```

## Predict

> "Modulo P" is like a clock with P hours. What is P + 5 on it?

## Check

```bash
forja test blockchain-from-scratch --stage 7
```

Next: `forja stage blockchain-from-scratch 8`
