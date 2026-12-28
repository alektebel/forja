# Stage 37: How deep?

**Edit:** `chain.py` → `Chain.confirmations`

## Context

A payment is in a block. Can you send the goods? If another branch wins, the payment is gone. The more blocks are on top, the harder that is.

## Your task

Return 1 if the transaction with this name is in the tip, 2 if it is in the block before it, and so on. If it is not on the line to the tip, return 0.

## Example

```python
>>> chain.confirmations(tx_id(payment))       # 2 blocks came after it
3
```

## Predict

> The payment is in a block, but on the other branch. What should the shop see?

## Check

```bash
forja test blockchain-from-scratch --stage 37
```

Next: `forja stage blockchain-from-scratch 38`
