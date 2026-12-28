# Stage 36: Goodbye

**Edit:** `events.py` → `Guest.close`

## Context

A Guest is a client of this server. It stands in several lists: the tables of the loop, the guests, and one timer. A guest who goes must disappear from all of them.

## Your task

Remove self.sock from loop.readers and loop.writers, cancel self.timer, remove self from self.server.guests, and close the socket. It must do no harm if something is not there, or if close is called twice.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> server = Server(loop, Listener(world), Store(loop.clock))
>>> guest = Guest(server, Client(world, server.listener, "ann", []).socket)
>>> loop.readers[guest.sock] = print; guest.close()
>>> guest.sock in loop.readers, guest.sock.closed
(False, True)
```

## Predict

> What could happen if the timer still rang after the guest has gone?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 36
```

Next: `forja stage concurrent-servers-from-scratch 37`
