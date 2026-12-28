# Stage 11: Ask once for everybody

**Edit:** `cache.py` → `SingleFlight.run`

## Context

A popular link expires. 200 visitors arrive before the new copy does, and each of them asks the database for the same thing.

## Your task

If work for this key is already running, wait for that task and return its result. Otherwise start it with self.sim.start(work()), keep the task in self.running, wait for it, and remove it at the end, even if it failed.

## Example

```python
>>> await flights.run('a', load_a)      # called by 200 tasks, load_a runs once
```

## Predict

> The work fails. What do the 199 others get, and what does visitor 201 get?

## Check

```bash
forja test infrastructure-from-scratch --stage 11
```

Next: `forja stage infrastructure-from-scratch 12`
