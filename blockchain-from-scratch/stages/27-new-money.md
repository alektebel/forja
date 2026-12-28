# Stage 27: New money

**Edit:** `blocks.py` → `reward`

## Context

Somebody has to work for the blocks, and new money must come from somewhere. One rule does both: who finds a block gets new coins. But each time fewer.

## Your task

Return the reward for a block at this height (how many blocks are before it): 5000 at first, and half of it after each HALVING blocks, rounded down.

## Example

```python
>>> reward(0), reward(99), reward(100), reward(200)
(5000, 5000, 2500, 1250)
```

## Predict

> 500000 in the first 100 blocks, then 250000, and so on. Where does it end, more or less?

## Check

```bash
forja test blockchain-from-scratch --stage 27
```

Next: `forja stage blockchain-from-scratch 28`
