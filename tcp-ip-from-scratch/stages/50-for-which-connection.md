# Stage 50: For which connection?

**Edit:** `stack.py` → `Stack.on_tcp`

## Context

A server has one port and a thousand visitors. What tells their segments apart? Our port, their ip and their port, all three together. (With several ips of our own, ours would count too.) That is the key in self.connections.

## Your task

Read the segment, and ignore it if it is broken. Find its connection. If there is none, but it is a SYN (without ACK or RST) for a port in self.servers, use self.make with this app. If there is still none, refuse. Otherwise call its on_segment, and then its app, if it has one.

## Not in this stage

- Somebody can send a million SYNs and never go on, and each takes memory. Real servers have an answer to that.

## Example

```python
>>> wire = Wire(World())
>>> stack = Stack(wire.world, [Card(wire, "02:00:00:00:00:01", "10.0.1.2", "10.0.1.0/24")])
>>> stack.servers[80] = lambda connection: print(connection.state)
>>> syn = write_segment("10.0.1.1", "10.0.1.2", Segment(50000, 80, 7000, 0, SYN, 8000))
>>> stack.on_tcp(Packet("10.0.1.1", "10.0.1.2", 6, syn))
SYN-RECEIVED
>>> list(stack.connections)
[(80, '10.0.1.1', 50000)]
```

## Predict

> Your browser opens two connections to the same server. What is different between them?

## Check

```bash
forja test tcp-ip-from-scratch --stage 50
```

Next: `forja stage tcp-ip-from-scratch 51`
