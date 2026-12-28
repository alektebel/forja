# Stage 25: A thread at the door

**Edit:** `threads.py` → `serve`

## Context

The door gets its own thread, and that starts a new one for each client. `python3 real.py threads` does the same with the real threads of your system.

## Your task

A generator: yield listener.can_accept, then accept. Start a thread for the client with threads.start(talk(sock, store)), and go on. When accept() raises OSError, return.

## Example

```python
>>> world = World(); door = Listener(world); world.at(60, door.close)
>>> ann = Client(world, door, "ann", [b"PING\r\n", 30])
>>> bob = Client(world, door, "bob", [b"PING\r\n"], start=1)
>>> threads = Threads(world); threads.start(serve(threads, door, Store(lambda: 0)))
>>> threads.run(), round(ann.log[0][0]), round(bob.log[0][0])
(True, 0, 1)
```

## Predict

> A real thread needs memory, perhaps 100 kilobytes. What do 100000 silent clients cost?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 25
```

Next: `forja stage concurrent-servers-from-scratch 26`
