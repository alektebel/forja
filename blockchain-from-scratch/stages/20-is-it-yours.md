# Stage 20: Is it yours?

**Edit:** `money.py` → `check_spends`

## Context

From now on you are the one who receives payments from strangers. Until September 2018, Bitcoin had a mistake here: versions 0.15 and 0.16 could accept a transaction that used the same coin twice.

## Your task

Raise Invalid if the transaction spends nothing, if it uses one coin twice, if a coin is not in `coins`, or if a signature is missing or is not that of the owner of the coin.

## Example

```python
>>> coins = {("t", 0): Coin(80, public(11))}
>>> check_spends(pay(coins, 11, G, 70, 1), coins)      # correct: nothing happens
```

## Predict

> Bob signs a payment with his own key, but uses a coin of ann. Which of the four conditions finds it?

## Check

```bash
forja test blockchain-from-scratch --stage 20
```

Next: `forja stage blockchain-from-scratch 21`
