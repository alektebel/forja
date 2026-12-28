# Stage 56: The last server

**Edit:** `waiting.py` → `serve`

## Context

Four servers, one language. Run `python3 run.py` to compare them, and `python3 real.py waiting` for the real network.

## Your task

Call listener.setblocking(False). Then again and again: attempt accept. On OSError, return. On None, wait with ready until somebody knocks, without a limit. Otherwise call sock.setblocking(False), and start a Task with talk for this client.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> door = Listener(world); world.at(60, door.close)
>>> ann = Client(world, door, "ann", [b"PING\r\n", 30])
>>> bob = Client(world, door, "bob", [b"PING\r\n"], start=1)
>>> task = Task(loop, serve(loop, door, Store(loop.clock))); loop.run()
>>> round(ann.log[0][0]), round(bob.log[0][0])
(0, 1)
```

## Predict

> You write `await talk(...)` in place of `Task(loop, talk(...))`. Which old server do you get?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 56
```

You finished the course.
