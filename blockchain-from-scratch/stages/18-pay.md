# Stage 18: Pay

**Edit:** `money.py` → `pay`

## Context

You pay 70 with coins of 50 and 30. The other 10 must come back to you, or they are lost. And whoever puts your payment into a block wants a fee.

## Your task

Choose coins for amount + fee. Make a coin of `amount` for `to`, and then one with the change for yourself, if there is any. Return the signed transaction. Nobody gets the fee: it is what is missing.

## Example

```python
>>> coins = {("t", 0): Coin(80, public(11))}
>>> tx = pay(coins, 11, G, amount=70, fee=1)
>>> [coin.amount for coin in tx.coins]
[70, 9]
```

## Predict

> In September 2023 a company paid a fee of almost 20 bitcoin by mistake, to move less than one. What could be wrong in a function like this one?

## Check

```bash
forja test blockchain-from-scratch --stage 18
```

Next: `forja stage blockchain-from-scratch 19`
