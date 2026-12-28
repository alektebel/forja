# Stage 43: Every second

**Edit:** `events.py` → `Server.clean`

## Context

Dead keys that nobody asks for must go, too. There is no second thread for it. But the loop can call a function again and again, if that sets its own next alarm.

## Your task

Call self.store.sweep(). Then let the loop call self.clean again after CLEAN seconds, and keep that Timer in self.cleaning.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> server = Server(loop, Listener(world), Store(loop.clock))
>>> server.store.values[b"a"], server.store.ends[b"a"] = b"1", 0.5
>>> loop.turn(); round(world.now), server.store.values
(1, {})
```

## Predict

> sweep needs half a second for a million keys. What do the clients see?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 43
```

Next: `forja stage concurrent-servers-from-scratch 44`
