# Stage 37: Do not wait for ever

**Edit:** `clicks.py` → `Batcher.tick`

## Context

At night there is one visit an hour, and the group is never full. So a clock looks at it from time to time.

## Your task

If there are items and the first one came at least self.seconds ago, return self.flush(). Otherwise return an empty list.

## Example

```python
>>> b.add('x', now=0)
[]
>>> b.tick(now=0.5), b.tick(now=1)
([], ['x'])
```

## Predict

> Items come every 0.9 seconds and the limit is 1 second. If you measured from the last one, when would the group leave?

## Check

```bash
forja test infrastructure-from-scratch --stage 37
```

Next: `forja stage infrastructure-from-scratch 38`
