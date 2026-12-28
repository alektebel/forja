# Stage 17: Out it goes

**Edit:** `host.py` → `Host.send`

## Context

A program says: this data, to this address. It does not care which wire it is, or who is next.

## Your task

Find the best route in self.routes. If there is none, return False. Otherwise make a Packet with the ip of the card of this route as sender, and with this ttl. Hand it over to route.via, or to `to` itself if via is None. Return True.

## Example

```python
>>> wire = Wire(World())
>>> host = Host(wire.world, [Card(wire, "02:00:00:00:00:01", "10.0.1.2", "10.0.1.0/24")])
>>> host.send("10.0.1.1", 1, b""), host.send("8.8.8.8", 1, b"")
(True, False)
```

## Predict

> The packet for 8.8.8.8 goes to your router first. Which ip is in the packet, and whose mac is in the frame?

## Check

```bash
forja test tcp-ip-from-scratch --stage 17
```

Next: `forja stage tcp-ip-from-scratch 18`
