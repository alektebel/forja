# Stage 22: It is done

**Edit:** `money.py` → `apply_tx`

## Context

The payment is correct. The old coins are gone, and new ones are there. This is all that money is here: a list of coins.

## Your task

Return a new dict: `coins` without those that `tx` spends, and with its new ones. The place of a new coin is (tx_id(tx), 0), (tx_id(tx), 1) and so on. Do not change `coins`.

## Example

```python
>>> tx = Tx((), (Coin(5, G),), "a gift")
>>> apply_tx(tx, {}) == {(tx_id(tx), 0): Coin(5, G)}
True
```

## Predict

> The same signed payment arrives a second time. What does check_spends say now?

## Check

```bash
forja test blockchain-from-scratch --stage 22
```

Next: `forja stage blockchain-from-scratch 23`
