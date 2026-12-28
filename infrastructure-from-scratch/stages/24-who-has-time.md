# Stage 24: Who has time?

**Edit:** `balance.py` → `least_busy`

## Context

Going round gives everyone the same number of requests, but some take a hundred times longer. One unlucky server gets all the slow ones.

## Your task

Return the server in `up` with the fewest requests in `busy`. One that is not in busy has 0. On a tie, return the first by name. If none is up, return None.

## Example

```python
>>> least_busy({'a': 5, 'b': 2, 'c': 2}, {'a', 'b', 'c'})
'b'
```

## Predict

> Two servers have 3 requests each, but one of them has the slow ones. Does this rule see that?

## Check

```bash
forja test infrastructure-from-scratch --stage 24
```

Next: `forja stage infrastructure-from-scratch 25`
