# Stage 51: How long should I wait?

**Edit:** `attack.py` → `wait_for`

## Context

The shop does not want formulas. It wants to know when to send the goods.

## Your task

Return the smallest number of confirmations, from 1 on, with a risk below `limit`. If the thief has half of the power or more, no number is enough: return None.

## Example

```python
>>> wait_for(0.1, limit=0.001)
4
>>> wait_for(0.3, limit=0.001)
29
```

## Predict

> The thief has 0.45 instead of 0.3. Is it a little longer, or much longer?

## Check

```bash
forja test blockchain-from-scratch --stage 51
```

Next: `forja stage blockchain-from-scratch 52`
