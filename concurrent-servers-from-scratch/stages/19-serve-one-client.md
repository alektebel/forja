# Stage 19: Serve one client

**Edit:** `blocking.py` → `talk`

## Context

sock.recv(4096) waits until something comes, and returns up to 4096 bytes. b"" means: the client will not say anything more. If the connection broke, recv and send raise an OSError.

## Your task

Make a Visit. Until recv returns b"" or the visit is over: hear what comes, send visit.out, and empty it. An OSError ends the talk quietly. Always close the socket at the end.

## Example

```python
>>> world = World(); door = Listener(world)
>>> ann = Client(world, door, "ann", [b"PI", 5, b"NG\r\n"])
>>> talk(ann.socket, Store(lambda: 0)); world.wait(lambda: ann.closed)
True
>>> ann.got, ann.closed > 5
(b'+PONG\r\n', True)
```

## Predict

> What does this function do during the 5 seconds?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 19
```

Next: `forja stage concurrent-servers-from-scratch 20`
