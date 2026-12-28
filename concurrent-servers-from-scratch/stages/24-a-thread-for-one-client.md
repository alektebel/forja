# Stage 24: A thread for one client

**Edit:** `threads.py` → `talk`

## Context

Compare this with blocking.talk. It is the same code, but before each recv and each send it yields. So the others work while this one waits.

## Your task

Do what blocking.talk does, as a generator. Before each recv: yield sock.can_read. Before each send: yield sock.can_write. send takes only a part, so go on until visit.out is empty.

## Not in this stage

- With real threads the code has no yield. The system stops a thread wherever it wants.

## Example

```python
>>> world = World(); door = Listener(world)
>>> ann = Client(world, door, "ann", [b"PING\r\n"])
>>> threads = Threads(world); threads.start(talk(ann.socket, Store(lambda: 0)))
>>> threads.run(), ann.socket.closed
(True, True)
```

## Predict

> Why can you not call send_all from blocking.py here?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 24
```

Next: `forja stage concurrent-servers-from-scratch 25`
