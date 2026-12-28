# Stage 41: First read, then ask

**Edit:** `events.py` → `Guest.balance`

## Context

A client asks a thousand questions and never reads the answers. They all wait in your memory. So stop listening to it: then its own questions get stuck, and it has to slow down.

## Your task

If more than FULL bytes are in visit.out, remove the socket from loop.readers. If at most half of FULL are left, and the visit is not over, put self.read into loop.readers. In between, change nothing.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> server = Server(loop, Listener(world), Store(loop.clock))
>>> guest = Guest(server, Client(world, server.listener, "ann", [99]).socket)
>>> guest.balance(); guest.sock in loop.readers
True
>>> guest.visit.out = b"x" * (FULL + 1); guest.balance(); guest.sock in loop.readers
False
```

## Predict

> Why not listen again as soon as there is one byte less than FULL?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 41
```

Next: `forja stage concurrent-servers-from-scratch 42`
