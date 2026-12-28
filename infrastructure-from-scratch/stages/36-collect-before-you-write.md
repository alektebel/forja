# Stage 36: Collect before you write

**Edit:** `clicks.py` → `Batcher.add`

## Context

Every visit is a click to store. 200 visits a second would be 200 writes. One write that says 'plus 50' costs the same as one that says 'plus 1'.

## Your task

Add the item to self.items. If it is the first of the group, remember the time in self.since. If the group now has self.size items, return self.flush(). Otherwise return an empty list.

## Example

```python
>>> b = Batcher(size=2, seconds=1)
>>> b.add('x', 0), b.add('y', 0)
([], ['x', 'y'])
```

## Predict

> The server dies with 49 clicks collected and a size of 50. What is lost?

## Check

```bash
forja test infrastructure-from-scratch --stage 36
```

Next: `forja stage infrastructure-from-scratch 37`
