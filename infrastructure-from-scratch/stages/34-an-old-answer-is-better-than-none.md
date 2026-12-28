# Stage 34: An old answer is better than none

**Edit:** `faults.py` → `read_or_stale`

## Context

The database is down and an entry in the cache is a minute too old. The link almost certainly still works. Most visitors will never know.

## Your task

Return await read(). If it raises Unavailable, return the link of the entry in the cache, however old it is. If there is no entry, let the error through.

## Example

```python
>>> link = await read_or_stale(cache, read, 'a')
```

## Predict

> The old entry says that this code does not exist. What do you return?

## Check

```bash
forja test infrastructure-from-scratch --stage 34
```

Next: `forja stage infrastructure-from-scratch 35`
