# Stage 51: Call somebody

**Edit:** `stack.py` → `Stack.connect`

## Context

A server waits at a port that everybody knows. The one who calls needs a port too, but any will do, as long as the key is new.

## Your task

Find the first port from 50000 to 65535 for which (port, ip, to_port) is not in self.connections. `port` in the arguments is the port of the server. Use self.make, emit a SYN, and return the connection.

## Example

```python
>>> wire = Wire(World())
>>> stack = Stack(wire.world, [Card(wire, "02:00:00:00:00:01", "10.0.1.2", "10.0.1.0/24")])
>>> c = stack.connect("10.0.1.1", 80)
>>> c.state, list(stack.connections)
('SYN-SENT', [(50000, '10.0.1.1', 80)])
```

## Predict

> How many connections can one computer have to the same port of the same server?

## Check

```bash
forja test tcp-ip-from-scratch --stage 51
```

Next: `forja stage tcp-ip-from-scratch 52`
