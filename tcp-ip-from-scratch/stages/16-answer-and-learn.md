# Stage 16: Answer, and learn

**Edit:** `host.py` → `Host.on_arp`

## Context

An ARP message has arrived at `card`. If it is not for this card, you ignore it. Otherwise it tells you the mac of the sender, and that may be what your packets are waiting for.

## Your task

If to_ip is not card.ip, do nothing. Otherwise remember the sender in self.macs. Hand over all packets that wait for this ip, and remove them from self.waiting. If it was a question, transmit an answer: an Arp of kind ANSWER, only to the sender.

## Not in this stage

- Real computers forget a mac after some minutes, because cards get replaced. Here a message from the new card to us corrects it.

## Example

```python
>>> wire = Wire(World())
>>> host = Host(wire.world, [Card(wire, "02:00:00:00:00:01", "10.0.1.2", "10.0.1.0/24")])
>>> host.on_arp(host.cards[0], Arp(1, "02:00:00:00:00:02", "10.0.1.1", NOBODY, "10.0.1.2"))
>>> host.macs
{'10.0.1.1': '02:00:00:00:00:02'}
>>> read_arp(read_frame(wire.log[0][1]).data).kind
2
```

## Predict

> Why learn from a question too, and not only from answers?

## Check

```bash
forja test tcp-ip-from-scratch --stage 16
```

Next: `forja stage tcp-ip-from-scratch 17`
