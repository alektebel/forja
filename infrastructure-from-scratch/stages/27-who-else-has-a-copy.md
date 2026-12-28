# Stage 27: Who else has a copy?

**Edit:** `balance.py` → `owners`

## Context

If only one server knows a link, losing it hurts. Keep each link on several servers. The circle already gives an order: just keep walking.

## Your task

Walk forward from place(key) and return the first n different servers, in the order you meet them. If there are fewer than n, return all.

## Example

```python
>>> ring = [(100, 'a'), (200, 'a'), (4294967295, 'b')]
>>> owners(ring, 'x', 2)
['b', 'a']
```

## Predict

> The next three positions all belong to server a. How many copies would you have if you took them?

## Check

```bash
forja test infrastructure-from-scratch --stage 27
```

Next: `forja stage infrastructure-from-scratch 28`
