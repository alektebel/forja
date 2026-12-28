# Stage 45: After a change

**Edit:** `node.py` → `Node.refresh`

## Context

The tip has changed. Perhaps by one block, perhaps to another branch. Now the pool is out of date.

## Your task

First clean the pool with self.coins(). Then try to add each transaction that chain.dropped(old, new tip) returns. If one raises Invalid, go on with the next.

## Example

```python
>>> node.refresh(old)                 # the payment was only on the old branch
>>> list(node.pool.txs.values()) == [payment]
True
```

## Predict

> The payment of the thief won on the new branch, with the same coin. What happens to the one to the shop?

## Check

```bash
forja test blockchain-from-scratch --stage 45
```

Next: `forja stage blockchain-from-scratch 46`
