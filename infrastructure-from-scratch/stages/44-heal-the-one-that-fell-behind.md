# Stage 44: Heal the one that fell behind

**Edit:** `copies.py` → `repair`

## Context

A machine was off for an hour. It is back, but it misses everything that happened. Nobody will write those items again, so somebody has to notice.

## Your task

Read the key from every replica and find the newest item. Write it to each replica that has something else. Return the names of those, in the order of the list.

## Example

```python
>>> await repair(replicas, 'a')
['r3']
```

## Predict

> All three machines agree. How many writes do you need?

## Check

```bash
forja test infrastructure-from-scratch --stage 44
```

Next: `forja stage infrastructure-from-scratch 45`
