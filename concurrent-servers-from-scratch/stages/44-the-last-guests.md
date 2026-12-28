# Stage 44: The last guests

**Edit:** `events.py` → `Server.stop`

## Context

A new version of the server is ready. Ctrl-C in `real.py events` calls this. If you simply stop the old one, answers are cut in the middle. Better: nobody comes in, and everybody inside still gets the whole answer.

## Your task

Remove the listener from loop.readers, and close it. Cancel self.cleaning. For each guest: set visit.over, and call guest.write(). Then the loop ends by itself.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> server = Server(loop, Listener(world), Store(loop.clock))
>>> ann = Client(world, server.listener, "ann", [99])
>>> loop.turn(); server.stop(); loop.run()
>>> len(server.guests), ann.socket.closed, world.now < 1
(0, True, True)
```

## Predict

> One guest reads very slowly. How long does the server need to stop?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 44
```

Next: `forja stage concurrent-servers-from-scratch 45`
