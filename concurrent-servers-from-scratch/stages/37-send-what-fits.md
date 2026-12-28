# Stage 37: Send what fits

**Edit:** `events.py` → `Guest.push`

## Context

blocking.send_all waits until everything is out. Here nobody may wait. So send what fits now, and keep the rest for later.

## Your task

If visit.out is not empty, attempt one sock.send, and take away what went out. If that was more than nothing, call if_written(self.touch). Return True. On another OSError the guest is gone: close, and return False.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> server = Server(loop, Listener(world), Store(loop.clock))
>>> guest = Guest(server, Client(world, server.listener, "ann", [99]).socket)
>>> guest.visit.out = b"x" * 9000; guest.sock.setblocking(False)
>>> guest.push(), len(guest.visit.out), guest.push(), len(guest.visit.out)
(True, 5000, True, 5000)
```

## Predict

> The second push sent nothing. Is that a mistake?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 37
```

Next: `forja stage concurrent-servers-from-scratch 38`
