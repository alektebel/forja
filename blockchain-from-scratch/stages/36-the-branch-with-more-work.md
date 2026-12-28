# Stage 36: The branch with more work

**Edit:** `chain.py` → `Chain.add`

## Context

Two computers find a block at the same moment, and now there are two branches. Both are correct. One rule decides, and it needs no vote: more work wins.

## Your task

Check the header and the body. Keep an Entry under the name of the block: height, the work of the whole line, and the coins after it. If its line has more work than that of self.tip, it is the new tip.

## Example

```python
>>> chain.add(block)
>>> chain.tip == block_id(block.header), chain.entries[chain.tip].height
(True, 1)
```

## Predict

> Both branches have the same work. Which one stays the tip?

## Check

```bash
forja test blockchain-from-scratch --stage 36
```

Next: `forja stage blockchain-from-scratch 37`
