# Stage 49: Nobody is here

**Edit:** `stack.py` → `Stack.refuse`

## Context

A segment arrives for a port where nobody waits. If you say nothing, the other end repeats it for minutes. So answer with RST. on_reset will believe it only with the right numbers.

## Your task

If the segment is a RST itself, do nothing. If it has an ACK, answer with RST and seq = its ack. Otherwise answer with RST | ACK, seq 0, and an ack that confirms all numbers of the segment. Everything else is 0. Send it to the sender of the packet, with the ports exchanged.

## Example

```python
>>> wire = Wire(World())
>>> stack = Stack(wire.world, [Card(wire, "02:00:00:00:00:01", "10.0.1.2", "10.0.1.0/24")])
>>> syn = Segment(50000, 81, 7000, 0, SYN, 8000)
>>> stack.refuse(Packet("10.0.1.1", "10.0.1.2", 6, write_segment("10.0.1.1", "10.0.1.2", syn)), syn)
>>> read_segment(stack.waiting["10.0.1.1"][0])
<81->50000 RST+ACK seq=0 ack=7001 window=0 b''>
```

## Predict

> What would two computers do that answer each RST with a RST?

## Check

```bash
forja test tcp-ip-from-scratch --stage 49
```

Next: `forja stage tcp-ip-from-scratch 50`
