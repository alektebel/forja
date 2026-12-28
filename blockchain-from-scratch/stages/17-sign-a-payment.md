# Stage 17: Sign a payment

**Edit:** `money.py` → `sign_tx`

## Context

The money moves only if its owner says so. One signature covers the whole transaction: which coins, who gets them, and how much.

## Your task

Return the same transaction, where each spend has the signature of tx_id(tx), made with this secret.

## Example

```python
>>> tx = Tx((Spend("t", 0), Spend("t", 1)), (Coin(5, G),))
>>> signed = sign_tx(tx, 11)
>>> [s.signature == sign(11, tx_id(tx)) for s in signed.spends]
[True, True]
```

## Predict

> Somebody changes who gets the money, after you signed. What happens?

## Check

```bash
forja test blockchain-from-scratch --stage 17
```

Next: `forja stage blockchain-from-scratch 18`
