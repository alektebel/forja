# Stage 10: Change a link

**Edit:** `cache.py` → `change_link`

## Context

The owner of a link changes its address. The database gets the new one, but the cache still has the old one for up to a minute.

## Your task

Write the new link to the database. Then remove the code from the cache, so that the next visit loads the new link.

## Not in this stage

- A load that was already running can still store the old link after you removed it. Real systems accept that for a minute, or add version numbers.

## Example

```python
>>> await change_link(cache, database, 'a', Link('https://new.example'))
```

## Predict

> You remove it from the cache first, and somebody visits while the write is on its way. What does the cache hold afterwards?

## Check

```bash
forja test infrastructure-from-scratch --stage 10
```

Next: `forja stage infrastructure-from-scratch 11`
