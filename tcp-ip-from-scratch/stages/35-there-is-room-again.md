# Stage 35: There is room again

**Edit:** `connection.py` → `Connection.read`

## Context

The program takes its bytes. If there was no room before, the other end has stopped sending. Somebody has to tell it to go on, and this can only be you.

## Your task

Take up to `most` bytes from the beginning of self.received and return them. If there was room for less than MSS before, and now there is room for MSS or more, emit a segment without flags or data. It carries the new window.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.wanted, c.received = 7001, bytes(8000)
>>> len(c.read(100))
100
>>> len(c.read(1500))
<50000->80 ACK seq=1000 ack=7001 window=1600 b''>
1500
```

## Predict

> Why not send one after every read, even for a single byte?

## Check

```bash
forja test tcp-ip-from-scratch --stage 35
```

Next: `forja stage tcp-ip-from-scratch 36`
