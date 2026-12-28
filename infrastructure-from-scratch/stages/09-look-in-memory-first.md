# Stage 9: Look in memory first

**Edit:** `cache.py` → `read_through`

## Context

Time to use the cache. Loading takes time, so this function is `async`: `await` gives you the result, and other visits go on meanwhile. The top of world.py explains it.

## Your task

If the cache has an entry (link, fresh_until) and sim.now is before fresh_until, return its link. Otherwise await load(code), store it with a new fresh_until and return it. Count from the moment the link arrives. Use cache_seconds, and spread with rng.random().

## Example

```python
>>> await read_through(cache, load, 'a', sim, rng)      # asks load
>>> await read_through(cache, load, 'a', sim, rng)      # does not
```

## Predict

> load takes 2 seconds. What goes wrong if you read sim.now before it, and not after?

## Check

```bash
forja test infrastructure-from-scratch --stage 9
```

Next: `forja stage infrastructure-from-scratch 10`
