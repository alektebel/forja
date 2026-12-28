# Stage 21: For me?

**Edit:** `host.py` → `Host.on_packet`

## Context

A packet is for you if its address belongs to one of your cards. It does not matter through which card it came.

## Your task

If packet.to is the ip of one of self.cards, call the function in self.handlers for its protocol, if there is one. If it is for somebody else, call self.pass_on, but only if self.router is true.

## Example

```python
>>> wire = Wire(World())
>>> host = Host(wire.world, [Card(wire, "02:00:00:00:00:01", "10.0.1.2", "10.0.1.0/24")])
>>> host.handlers[99] = print
>>> host.on_packet(Packet("10.0.1.1", "10.0.1.2", 99, b"hi"))
Packet(sender='10.0.1.1', to='10.0.1.2', protocol=99, data=b'hi', ttl=64)
```

## Predict

> Your laptop gets a packet for somebody else. Why should it not pass it on?

## Check

```bash
forja test tcp-ip-from-scratch --stage 21
```

Next: `forja stage tcp-ip-from-scratch 22`
