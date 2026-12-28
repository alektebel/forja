# Stage 53: recv with patience

**Edit:** `waiting.py` → `receive`

## Context

Now you write the server for the last time. attempt and ready together make a recv that waits, while all others go on. Only an await that really waits gives the others their turn.

## Your task

First wait until the socket can be read: `ready` with loop.readers, inside of `within`, at most IDLE seconds. Then attempt sock.recv(4096), and return the data. If it gives None, begin again. Wait first in every case, also if data is there already.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> ann = Client(world, Listener(world), "ann", [5, b"hi"]); ann.socket.setblocking(False)
>>> task = Task(loop, receive(loop, ann.socket)); loop.run(); task.value
b'hi'
```

## Predict

> If you tried first, and waited only for None: what could a client do that sends without a pause?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 53
```

Next: `forja stage concurrent-servers-from-scratch 54`
