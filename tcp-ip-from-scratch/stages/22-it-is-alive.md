# Stage 22: It is alive

**Edit:** `host.py` → `Host.on_frame`

## Context

The last function that you write in this file: bytes arrive at a card. Now all the others get something to do, and `python3 run.py` lets computers ping each other through two routers.

## Your task

Read the frame. Ignore it if it is not for card.mac or EVERYBODY. If its kind is ARP, read the Arp and call self.on_arp(card, arp). If it is IP, read the packet and call self.on_packet(packet). Ignore what cannot be read.

## Example

```python
>>> world = World(); wire = Wire(world)
>>> one = Host(world, [Card(wire, "02:00:00:00:00:01", "10.0.1.1", "10.0.1.0/24")])
>>> two = Host(world, [Card(wire, "02:00:00:00:00:02", "10.0.1.2", "10.0.1.0/24")])
>>> sent = one.send("10.0.1.2", 1, write_ping(Ping(8, 7, 1, b"hi")))
>>> done = world.run(1)
>>> one.pings
[('10.0.1.2', Ping(kind=0, id=7, number=1, data=b'hi'))]
```

## Predict

> How many frames go over the wire for this first ping? And for the second?

## Check

```bash
forja test tcp-ip-from-scratch --stage 22
```

Next: `forja stage tcp-ip-from-scratch 23`
