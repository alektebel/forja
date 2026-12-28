# Stage 40: Again

**Edit:** `connection.py` → `Connection.resend`

## Context

Until now, everything had to arrive. From here on, it may get lost. SYN, data and FIN all wait in `flight`, so one function can repeat all of them.

## Your task

Transmit the first segment in self.flight again, with the same seq and data. But ack and window should be those of now, and if self.wanted is known, it has an ACK. Set `again` of this Flight to True.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.emit(SYN); c.wanted = 7001
<50000->80 SYN seq=1000 ack=0 window=8000 b''>
>>> c.resend()
<50000->80 SYN+ACK seq=1000 ack=7001 window=8000 b''>
>>> c.next, c.flight[0].again
(1001, True)
```

## Predict

> Why not use emit for this?

## Check

```bash
forja test tcp-ip-from-scratch --stage 40
```

Next: `forja stage tcp-ip-from-scratch 41`
