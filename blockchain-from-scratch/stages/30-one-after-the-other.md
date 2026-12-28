# Stage 30: One after the other

**Edit:** `blocks.py` → `run_txs`

## Context

In a block, a payment can use a coin that the payment before it made. So check and apply go together, one by one.

## Your task

For each transaction: check its spends, check its amounts, add its fee, and apply it. Return (coins after all of them, sum of the fees).

## Example

```python
>>> coins = {("t", 0): Coin(80, public(11))}
>>> after, fees = run_txs([pay(coins, 11, G, 70, 1)], coins)
>>> fees, sum(coin.amount for coin in after.values())
(1, 79)
```

## Predict

> A block holds two payments that use the same coin. What happens?

## Check

```bash
forja test blockchain-from-scratch --stage 30
```

Next: `forja stage blockchain-from-scratch 31`
