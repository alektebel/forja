# Stage 29: How much may they take?

**Edit:** `blocks.py` → `check_first`

## Context

A first transaction makes money out of nothing, so everybody has to look at it. A miner who takes one coin too many gets nothing at all.

## Your task

Raise Invalid if `first` has spends, if its note is not the one that first_tx gives for this height, if one of its coins is negative, or if its coins together are worth more than `most`. Less than `most` is fine.

## Example

```python
>>> check_first(first_tx(7, "ann", 5000), 7, most=5000)      # correct: nothing happens
```

## Predict

> A miner makes two coins: 1000000 and -995000. Together that is 5000. What would they gain?

## Check

```bash
forja test blockchain-from-scratch --stage 29
```

Next: `forja stage blockchain-from-scratch 30`
