# Stage 39: Hear, and answer

**Edit:** `events.py` → `Guest.read`

## Context

The loop calls this when something has come. It is the old talk, cut into pieces: what was a `while` there is the loop now.

## Your task

Attempt recv(4096). On OSError: close, return. On None: return. If data came: visit.hear(data), then if_written(self.touch). If b"" came, set visit.over. If the visit is over now, remove the socket from loop.readers. Then call self.write().

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> server = Server(loop, Listener(world), Store(loop.clock))
>>> ann = Client(world, Listener(world), "ann", [b"PING\r\n", 9])
>>> guest = Guest(server, ann.socket); loop.readers[ann.socket] = guest.read
>>> loop.turn(); world.wait(lambda: ann.got); ann.got
True
b'+PONG\r\n'
```

## Predict

> After b"" the socket can always be read. What would the loop do if it stayed in loop.readers?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 39
```

Next: `forja stage concurrent-servers-from-scratch 40`
