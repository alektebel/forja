# Stage 20: To the right program

**Edit:** `host.py` → `Host.on_datagram`

## Context

self.ports knows which function waits at which port. After this stage and two more, a computer can ask another one for the address of a name.

## Your task

Read the datagram in the packet. If its to_port is in self.ports, call the function there with the sender (an ip) and the datagram. Otherwise do nothing.

## Not in this stage

- A real computer sends a message if nobody waits at the port.

## Example

```python
>>> wire = Wire(World())
>>> host = Host(wire.world, [Card(wire, "02:00:00:00:00:01", "10.0.1.2", "10.0.1.0/24")])
>>> host.ports[53] = lambda sender, datagram: print(sender, "says", datagram.data)
>>> host.on_datagram(Packet("10.0.1.1", "10.0.1.2", 17, write_datagram("10.0.1.1", "10.0.1.2", Datagram(5000, 53, b"hi"))))
10.0.1.1 says b'hi'
```

## Predict

> How can the program answer? What does it know about the sender?

## Check

```bash
forja test tcp-ip-from-scratch --stage 20
```

Next: `forja stage tcp-ip-from-scratch 21`
