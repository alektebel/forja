# Stage 54: send with patience

**Edit:** `waiting.py` → `send_all`

## Context

The same for sending. Compare it with send_all in blocking.py. This one also has a limit for somebody who never reads.

## Your task

Send all of data. Attempt sock.send. If it gives None, wait with ready and loop.writers, at most IDLE seconds, and try again. The limit begins again each time that something went out.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> ann = Client(world, Listener(world), "ann", [99], speed=1000); ann.socket.setblocking(False)
>>> task = Task(loop, send_all(loop, ann.socket, b"x" * 9000)); loop.run()
>>> task.done, len(ann.got) + len(ann.socket.outside), 4 < world.now < 6
(True, 9000, True)
```

## Predict

> In events.py, `balance` stops a guest who does not read. Why does this server not need it?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 54
```

Next: `forja stage concurrent-servers-from-scratch 55`
