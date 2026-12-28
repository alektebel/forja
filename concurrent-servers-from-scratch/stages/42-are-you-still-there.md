# Stage 42: Are you still there?

**Edit:** `events.py` → `Guest.touch`

## Context

Some clients never say goodbye: a laptop is closed, a phone is in a tunnel. Without a limit they stay for ever, and one day the server is full of them.

## Your task

The guest has done something just now. Cancel self.timer, and set a new one: after IDLE seconds, call self.close.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> server = Server(loop, Listener(world), Store(loop.clock))
>>> guest = Guest(server, Client(world, server.listener, "ann", [99]).socket)
>>> guest.touch(); world.now = 20.0; guest.touch(); guest.timer.when
80.0
```

## Predict

> A client reads a long answer for 5 minutes and says nothing. Why does it stay?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 42
```

Next: `forja stage concurrent-servers-from-scratch 43`
