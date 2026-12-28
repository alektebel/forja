# Stage 19: Yes, I am here

**Edit:** `host.py` → `Host.on_ping`

## Context

Somebody asks if you are there. Your computer answers this by itself, without any program.

## Your task

Read the ping in the packet. If it is an ECHO, send it back to the sender: the same id, number and data, but kind REPLY. Keep every other kind in self.pings, as a pair (sender, ping). Ignore what cannot be read.

## Example

```python
>>> wire = Wire(World())
>>> host = Host(wire.world, [Card(wire, "02:00:00:00:00:01", "10.0.1.2", "10.0.1.0/24")])
>>> host.on_ping(Packet("10.0.1.1", "10.0.1.2", 1, write_ping(Ping(8, 7, 1, b"hi"))))
>>> read_ping(host.waiting["10.0.1.1"][0].data)
Ping(kind=0, id=7, number=1, data=b'hi')
```

## Predict

> What would happen if you also answered a REPLY?

## Check

```bash
forja test tcp-ip-from-scratch --stage 19
```

Next: `forja stage tcp-ip-from-scratch 20`
