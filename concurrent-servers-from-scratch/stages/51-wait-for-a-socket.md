# Stage 51: Wait for a socket

**Edit:** `future.py` → `ready`

## Context

The same idea for a socket: the loop calls a function when it is ready. This time that function settles a Future.

## Your task

Put a function into table[sock] that settles a Future. Await the Future. Afterwards, and also after an error, remove sock from the table.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> ann = Client(world, Listener(world), "ann", [5, b"hi"])
>>> async def work():
...     await ready(loop, loop.readers, ann.socket); print(ann.socket.recv(9))
>>> task = Task(loop, work()); loop.run()
b'hi'
```

## Predict

> What happens if two tasks wait to read from the same socket?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 51
```

Next: `forja stage concurrent-servers-from-scratch 52`
