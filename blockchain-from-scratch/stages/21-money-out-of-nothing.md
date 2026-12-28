# Stage 21: Money out of nothing

**Edit:** `money.py` → `check_amounts`

## Context

In August 2010 somebody made 184 billion bitcoin in one transaction. A sum was too large for the machine and became negative, and nobody had checked. Python has no such limit, but other mistakes are left.

## Your task

Raise Invalid if a new coin is worth less than 1, or if the new coins are together worth more than those that are spent.

## Example

```python
>>> coins = {("t", 0): Coin(80, G)}
>>> check_amounts(Tx((Spend("t", 0),), (Coin(70, G),)), coins)      # correct
```

## Predict

> You make two coins: 1000 for you, and -930 for somebody else. Is the sum right?

## Check

```bash
forja test blockchain-from-scratch --stage 21
```

Next: `forja stage blockchain-from-scratch 22`
