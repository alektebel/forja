# Stage 35: Look at the head first

**Edit:** `chain.py` → `Chain.check_header`

## Context

A header is small, and checking it takes no time. To get a bad block past it, somebody has to do real work first. So this check comes before all others.

## Your task

The parent is known. Raise Invalid if the time is not later than that of the parent, if the target is not the one from target_after, or if there is not enough work.

## Example

```python
>>> chain.check_header(mine(Header(chain.tip, "r", 60, target)))      # correct
```

## Predict

> Why may a miner not choose the target?

## Check

```bash
forja test blockchain-from-scratch --stage 35
```

Next: `forja stage blockchain-from-scratch 36`
