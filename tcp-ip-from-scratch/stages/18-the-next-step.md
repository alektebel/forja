# Stage 18: The next step

**Edit:** `host.py` → `Host.pass_on`

## Context

A router is a computer with several cards that passes on what is not for it. If two routers point at each other, a packet would run for ever. So each step takes 1 from ttl, and at the end the packet is thrown away.

## Your task

If ttl is 1 or less, send a Ping to the sender: kind TOO_OLD, id 0, number 0, and as data the first 28 bytes of the packet. Otherwise find the best route and hand over the packet with ttl - 1. If there is no route, do nothing.

## Example

```python
>>> left, right = Wire(World()), Wire(World())
>>> router = Host(left.world, [Card(left, "02:00:00:00:00:01", "10.0.1.1", "10.0.1.0/24"), Card(right, "02:00:00:00:00:02", "10.0.2.1", "10.0.2.0/24")], router=True)
>>> router.pass_on(Packet("10.0.1.2", "10.0.2.2", 17, b"hi", ttl=9))
>>> router.waiting["10.0.2.2"][0].ttl
8
```

## Predict

> You send packets with ttl 1, 2, 3 and so on. What do you learn from the messages that come back?

## Check

```bash
forja test tcp-ip-from-scratch --stage 18
```

Next: `forja stage tcp-ip-from-scratch 19`
