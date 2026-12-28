# Stage 38: What was lost

**Edit:** `chain.py` → `Chain.dropped`

## Context

Another branch won. The payments of the old one were correct, and their owners think that they are done. Somebody has to pick them up.

## Your task

Return the transactions that are in blocks on the line to `old`, but in none on the line to `new`. Leave out the first transaction of each block. The order is the one from the old line.

## Example

```python
>>> chain.dropped(old, new) == [payment]
True
```

## Predict

> Why should nobody pick up the first transactions?

## Check

```bash
forja test blockchain-from-scratch --stage 38
```

Next: `forja stage blockchain-from-scratch 39`
