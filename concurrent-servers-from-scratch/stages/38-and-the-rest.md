# Stage 38: And the rest?

**Edit:** `events.py` → `Guest.write`

## Context

After a push, something may be left. Then the loop has to call us again when there is room. And a guest whose visit is over can go only when the whole answer is out.

## Your task

Push. If the guest is gone, return. If something is left, put self.write into loop.writers. If not, remove it from there, and if the visit is over, close and return. At the end call if_written(self.balance).

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> server = Server(loop, Listener(world), Store(loop.clock))
>>> guest = Guest(server, Client(world, server.listener, "ann", [99]).socket)
>>> guest.visit.out = b"x" * 9000; guest.sock.setblocking(False)
>>> guest.write(); guest.sock in loop.writers
True
```

## Predict

> A socket almost always has room. Why not leave it in loop.writers all the time?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 38
```

Next: `forja stage concurrent-servers-from-scratch 39`
