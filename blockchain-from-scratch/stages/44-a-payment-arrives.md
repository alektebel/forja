# Stage 44: A payment arrives

**Edit:** `node.py` → `Node.on_tx`

## Context

Every computer hears of every payment, often many times and from different sides. If each one told it again each time, the messages would never end.

## Your task

If the payment is already in self.pool.txs, do nothing. Otherwise try to add it to the pool with self.coins(). If that raises Invalid, forget it. If it works, tell all but the sender: the kind is "tx".

## Example

```python
>>> node.on_tx("bob", payment)
>>> node.on_tx("eve", payment)
>>> node.network.sent == [("ann", "eve", "tx", payment)]
True
```

## Predict

> A stranger sends you a million wrong payments. How many do you pass on?

## Check

```bash
forja test blockchain-from-scratch --stage 44
```

Next: `forja stage blockchain-from-scratch 45`
