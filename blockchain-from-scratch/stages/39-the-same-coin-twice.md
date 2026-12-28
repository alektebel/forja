# Stage 39: The same coin twice

**Edit:** `pool.py` → `Pool.rivals`

## Context

A payment needs a block, and until then it waits in the pool. What if another one arrives that wants to use the same coin? Only one of them can be right.

## Your task

Return the names of all transactions in self.txs that use at least one coin that `tx` uses too. self.txs is {name: transaction}, and spend[:2] is the place of a coin.

## Example

```python
>>> pool.txs = {"a": Tx((Spend("t", 0),), ()), "b": Tx((Spend("t", 1),), ())}
>>> pool.rivals(Tx((Spend("t", 1), Spend("t", 2)), ()))
['b']
```

## Predict

> Is this always somebody who wants to cheat?

## Check

```bash
forja test blockchain-from-scratch --stage 39
```

Next: `forja stage blockchain-from-scratch 40`
