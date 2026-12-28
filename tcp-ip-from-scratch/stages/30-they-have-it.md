# Stage 30: They have it

**Edit:** `connection.py` → `Connection.on_ack`

## Context

The other end says: I have everything before this number. So those segments can leave `flight`. A wrong number must not be believed: it may be old, or invented.

## Your task

If segment.ack is behind self.oldest or ahead of self.next, return 0. Otherwise remember the window. If something is new: move self.oldest, keep in flight only segments that are not confirmed completely, and set the alarm again. Return how many numbers are new.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.emit(SYN)
<50000->80 SYN seq=1000 ack=0 window=8000 b''>
>>> c.on_ack(Segment(80, 50000, 7000, 1001, SYN | ACK, 4000))
1
>>> c.oldest, c.flight
(1001, [])
```

## Predict

> Three segments are in flight, and only the last ACK arrives. What do you know about the first two?

## Check

```bash
forja test tcp-ip-from-scratch --stage 30
```

Next: `forja stage tcp-ip-from-scratch 31`
