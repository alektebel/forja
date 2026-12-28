# Stage 29: Hello

**Edit:** `connection.py` → `Connection.on_syn`

## Context

Both ends choose a first number by chance and tell it with a SYN. One says SYN. The other answers with its own SYN, and an ACK for the first. After the last ACK, both know everything. This is the famous handshake.

## Your task

If self.wanted is known already, do nothing. Otherwise the next number we want is the one after their SYN (0 comes after 4294967295). Remember their window too. If we have not sent anything yet (next is still oldest), emit our own SYN.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.on_syn(Segment(80, 50000, 7000, 0, SYN, 4000))
<50000->80 SYN+ACK seq=1000 ack=7001 window=8000 b''>
>>> c.wanted, c.window
(7001, 4000)
```

## Predict

> If each connection began with number 0, what could a late segment from an old connection do?

## Check

```bash
forja test tcp-ip-from-scratch --stage 29
```

Next: `forja stage tcp-ip-from-scratch 30`
