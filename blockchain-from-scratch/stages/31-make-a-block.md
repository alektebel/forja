# Stage 31: Make a block

**Edit:** `blocks.py` → `make_block`

## Context

Now put it together: the payments, your reward, the root, and the work.

## Your task

Put a first transaction before `txs`. It pays reward(height) and all fees to `owner`. root is the Merkle root of the names of all transactions. Return the Block with the mined header.

## Example

```python
>>> block = make_block("p", 3, 60, 2**255, (), {}, "ann")
>>> block.txs[0].coins[0].amount, enough_work(block.header)
(5000, True)
```

## Predict

> You change one payment after you found the nonce. What do you have to do?

## Check

```bash
forja test blockchain-from-scratch --stage 31
```

Next: `forja stage blockchain-from-scratch 32`
