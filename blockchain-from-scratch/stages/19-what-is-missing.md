# Stage 19: What is missing

**Edit:** `money.py` → `fee`

## Context

The fee is written nowhere. It is the difference between what goes in and what comes out.

## Your task

Return the sum of the amounts of the coins that `tx` spends, less the sum of those that it makes. spend[:2] is the place of a coin in `coins`.

## Example

```python
>>> coins = {("t", 0): Coin(80, G)}
>>> fee(Tx((Spend("t", 0),), (Coin(70, G), Coin(9, G))), coins)
1
```

## Predict

> What does a negative fee mean?

## Check

```bash
forja test blockchain-from-scratch --stage 19
```

Next: `forja stage blockchain-from-scratch 20`
