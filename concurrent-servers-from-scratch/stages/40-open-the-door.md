# Stage 40: Open the door

**Edit:** `events.py` → `Server.welcome`

## Context

The door is a socket too: it can be read when somebody knocks. Perhaps it is more than one. Now `python3 real.py events` is a real server.

## Your task

As long as attempt(self.listener.accept) finds somebody: call sock.setblocking(False), make a Guest(self, sock), add it to self.guests, put guest.read into loop.readers, and call if_written(guest.touch).

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> server = Server(loop, Listener(world), Store(loop.clock))
>>> for name in ("ann", "bob"): client = Client(world, server.listener, name, [99])
>>> world.step(), world.step(); server.welcome(); len(server.guests)
(True, True)
2
```

## Predict

> What happens if you forget setblocking(False), and everything seems to work?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 40
```

Next: `forja stage concurrent-servers-from-scratch 41`
