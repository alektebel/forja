# Stage 5: Remember what was used

**Edit:** `cache.py` → `LRU.get`

## Context

Links now live in a database, and asking it is slow. So keep some in memory. Memory is limited: you must know which one was used least recently (LRU).

## Your task

Return the entry for key, or None if it is not there. Reading an entry makes it the most recently used, so it moves to the end of self.entries.

## Example

```python
>>> lru.entries
{'a': 1, 'b': 2}
>>> lru.get('a')
1
>>> lru.entries
{'b': 2, 'a': 1}
```

## Predict

> The entries are a, b, c in that order, and you read b. What is the order now?

## Check

```bash
forja test infrastructure-from-scratch --stage 5
```

Next: `forja stage infrastructure-from-scratch 6`
