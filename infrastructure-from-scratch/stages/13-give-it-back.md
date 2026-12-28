# Stage 13: Give it back

**Edit:** `pool.py` → `Pool.release`

## Context

Somebody has finished with a connection. There may be people in the queue, and they do not look by themselves: you have to wake them.

## Your task

If somebody is in self.waiting, take out the one who waited longest and call .set(connection) on it. If nobody waits, add the connection to self.idle.

## Example

```python
>>> pool.release(connection)
```

## Predict

> Someone is waiting, and you put the connection with the idle ones. Who wakes the one who waits?

## Check

```bash
forja test infrastructure-from-scratch --stage 13
```

Next: `forja stage infrastructure-from-scratch 14`
