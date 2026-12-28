# Stage 41: The best first

**Edit:** `pool.py` → `Pool.pick`

## Context

A block has only so much room. The miner gets the fees, so guess who goes first.

## Your task

Return a list of the waiting transactions with the highest fees, the highest first, but not more than `most`.

## Not in this stage

- In Bitcoin a block has a limit for its size, so miners look at the fee for each byte.

## Example

```python
>>> [fee(tx, coins) for tx in pool.pick(coins, most=2)]      # waiting: 3, 9 and 5
[9, 5]
```

## Predict

> Your payment is large, and the fee is small. Does the amount help?

## Check

```bash
forja test blockchain-from-scratch --stage 41
```

Next: `forja stage blockchain-from-scratch 42`
