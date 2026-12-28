# Stage 16: Which coins?

**Edit:** `money.py` → `choose`

## Context

You want to pay 70, and your wallet has coins of 50, 30 and 5. A coin can only be used as a whole. So first you choose.

## Your task

`coins` is a dict {place: Coin}. Return a list with places of coins of this owner, the largest first, until they are worth `amount` or more together. If all of them are not enough, raise Invalid.

## Example

```python
>>> coins = {("t", 0): Coin(30, "ann"), ("t", 1): Coin(50, "ann"), ("t", 2): Coin(99, "bob")}
>>> choose(coins, "ann", 70)
[('t', 1), ('t', 0)]
```

## Predict

> After you pay 70 with 50 and 30, what should happen to the other 10?

## Check

```bash
forja test blockchain-from-scratch --stage 16
```

Next: `forja stage blockchain-from-scratch 17`
