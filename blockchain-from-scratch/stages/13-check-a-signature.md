# Stage 13: Check a signature

**Edit:** `keys.py` → `verify`

## Context

Everybody else knows only the public key, the message and the signature. That is enough: multiply both sides of s = k + challenge * secret by G.

## Your task

Return whether s * G equals point + challenge * owner. If the point is not on the curve, or s is not from 0 to N - 1, return False.

## Example

```python
>>> verify(public(11), "pay 10", sign(11, "pay 10"))
True
>>> verify(public(11), "pay 99", sign(11, "pay 10"))
False
```

## Predict

> Where in this equation is the secret?

## Check

```bash
forja test blockchain-from-scratch --stage 13
```

Next: `forja stage blockchain-from-scratch 14`
