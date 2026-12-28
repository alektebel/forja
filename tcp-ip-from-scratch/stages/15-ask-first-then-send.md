# Stage 15: Ask first, then send

**Edit:** `host.py` → `Host.hand_over`

## Context

You want to send a packet to a computer on your wire, but you know only its ip. If you have asked before, the mac is in self.macs. If not, the packet has to wait.

## Your task

If the mac for `ip` is known, transmit the packet as a frame of kind IP. If not, add the packet to the list self.waiting[ip] and transmit a question: a frame of kind ARP to EVERYBODY, with NOBODY as to_mac.

## Example

```python
>>> wire = Wire(World())
>>> host = Host(wire.world, [Card(wire, "02:00:00:00:00:01", "10.0.1.2", "10.0.1.0/24")])
>>> host.hand_over(host.cards[0], "10.0.1.1", Packet("10.0.1.2", "10.0.1.1", 1, b""))
>>> read_frame(wire.log[0][1]).to, list(host.waiting)
('ff:ff:ff:ff:ff:ff', ['10.0.1.1'])
```

## Predict

> The question gets lost, and nobody answers. What happens to the packet?

## Check

```bash
forja test tcp-ip-from-scratch --stage 15
```

Next: `forja stage tcp-ip-from-scratch 16`
