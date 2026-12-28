# Stage 33: From the first to the last

**Edit:** `chain.py` → `Chain.line`

## Context

Each block names its parent. So from any block there is exactly one way back to the beginning.

## Your task

Return the names of all blocks from the first one to `name`, in this order. self.entries[name] has the block and its height. The first block has height 0.

## Example

```python
>>> chain.line(third) == [first, second, third]
True
```

## Predict

> Two blocks have the same parent. What do their lines have in common?

## Check

```bash
forja test blockchain-from-scratch --stage 33
```

Next: `forja stage blockchain-from-scratch 34`
