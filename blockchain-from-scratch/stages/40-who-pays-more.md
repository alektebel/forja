# Stage 40: Who pays more?

**Edit:** `pool.py` → `Pool.add`

## Context

Your payment has been waiting for hours, because the fee was too small. You want to send it again with a higher fee. For the pool that looks like cheating. So there is a rule.

## Your task

Check the spends and the amounts. If there are rivals, `tx` must have a higher fee than all of them together. Otherwise raise Invalid and change nothing. If it has, the rivals go. Then keep `tx` under its name.

## Not in this stage

- A payment that uses a coin from another waiting payment must wait outside. Real pools can deal with that.

## Example

```python
>>> pool.add(pay(coins, 11, G, 70, fee=1), coins)
>>> pool.add(pay(coins, 11, G, 70, fee=5), coins)
>>> [fee(tx, coins) for tx in pool.txs.values()]
[5]
```

## Predict

> Why does the new one have to pay more, and not the same?

## Check

```bash
forja test blockchain-from-scratch --stage 40
```

Next: `forja stage blockchain-from-scratch 41`
