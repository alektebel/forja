# Stage 15: The name of a payment

**Edit:** `money.py` → `tx_id`

## Context

A transaction uses up coins and makes new ones. Look at Coin, Spend and Tx in world.py. Others must be able to point to it, so it needs a name.

## Your task

Return the digest of a list with three parts: a list of (spend.tx, spend.index) for each spend, the coins, and the note. The signatures are not in it.

## Example

```python
>>> tx = Tx((), (Coin(5, G),), "a gift")
>>> tx_id(tx) == digest([[], tx.coins, "a gift"])
True
```

## Predict

> You are going to sign the name of the transaction. So why can the signature not be part of it?

## Check

```bash
forja test blockchain-from-scratch --stage 15
```

Next: `forja stage blockchain-from-scratch 16`
