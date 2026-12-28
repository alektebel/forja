# Stage 42: Tidy up

**Edit:** `pool.py` → `Pool.clean`

## Context

A new block came. Some payments of the pool are in it, and others want coins that are gone now. Neither has to wait any more.

## Your task

Remove each transaction from self.txs that uses a coin that is not in `coins`.

## Example

```python
>>> pool.txs = {"a": Tx((Spend("t", 0),), ()), "b": Tx((Spend("t", 1),), ())}
>>> pool.clean({("t", 1): Coin(5, G)})
>>> list(pool.txs)
['b']
```

## Predict

> How does this also remove the payments that are in the new block?

## Check

```bash
forja test blockchain-from-scratch --stage 42
```

Next: `forja stage blockchain-from-scratch 43`
