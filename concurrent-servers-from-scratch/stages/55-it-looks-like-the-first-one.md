# Stage 55: It looks like the first one

**Edit:** `waiting.py` → `talk`

## Context

Put it next to blocking.talk. Only `await` is new. But there one client stopped all the others, and here hundreds can wait at the same time.

## Your task

Do what blocking.talk does, with await receive(loop, sock) and await send_all(loop, sock, visit.out). An OSError ends the talk quietly. A TimeoutError is one too. Always close the socket.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> ann = Client(world, Listener(world), "ann", [b"PING\r\n", 1000]); ann.socket.setblocking(False)
>>> task = Task(loop, talk(loop, ann.socket, Store(loop.clock))); loop.run()
>>> ann.got, round(world.now)
(b'+PONG\r\n', 60)
```

## Predict

> Between which two lines can another client change the store? With threads, where?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 55
```

Next: `forja stage concurrent-servers-from-scratch 56`
