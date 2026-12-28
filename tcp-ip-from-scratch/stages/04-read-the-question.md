# Stage 4: Read the question

**Edit:** `frames.py` → `read_arp`

## Context

ARP was made for many kinds of networks. The first 6 bytes say which kinds of addresses follow. We know only one.

## Your task

Return the Arp in these bytes, or None if they do not begin with ARP_HEAD or are fewer than 28. There may be more: those are the zeros that filled up the frame.

## Example

```python
>>> read_arp(ARP_HEAD + bytes([0, 2, 2, 0, 0, 0, 0, 2, 10, 0, 1, 1, 2, 0, 0, 0, 0, 1, 10, 0, 1, 2]))
Arp(kind=2, mac='02:00:00:00:00:02', ip='10.0.1.1', to_mac='02:00:00:00:00:01', to_ip='10.0.1.2')
```

## Predict

> Anybody can answer the question with their own mac. What could they do then?

## Check

```bash
forja test tcp-ip-from-scratch --stage 4
```

Next: `forja stage tcp-ip-from-scratch 5`
