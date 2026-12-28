# Stage 25: How much was that?

**Edit:** `blocks.py` → `work`

## Context

From a block alone you can see how much work was in it, without knowing who did it. That will decide everything later.

## Your task

Return how many tries a block with this target needs on average, as a whole number. There are 2**256 numbers, and `target` of them are good.

## Example

```python
>>> work(2**252)
16
>>> work(2**250)
64
```

## Predict

> Somebody was lucky and found the block at the first try. Does it count less?

## Check

```bash
forja test blockchain-from-scratch --stage 25
```

Next: `forja stage blockchain-from-scratch 26`
