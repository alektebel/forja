# Stage 24: Dig

**Edit:** `blocks.py` → `mine`

## Context

You cannot choose the fingerprint of a block. You can only change something and look again. The nonce is there for that: a number that means nothing.

## Your task

Return the header with a nonce that gives enough work. Try header.nonce first, then the next, and so on, and take the first that is good.

## Example

```python
>>> header = mine(Header("p", "r", time=0, target=2**252))
>>> enough_work(header)
True
```

## Predict

> How long does it take to check the work of somebody who tried for ten minutes?

## Check

```bash
forja test blockchain-from-scratch --stage 24
```

Next: `forja stage blockchain-from-scratch 25`
