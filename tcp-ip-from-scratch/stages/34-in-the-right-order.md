# Stage 34: In the right order

**Edit:** `connection.py` → `Connection.on_data`

## Context

Segments overtake each other, or one gets lost and the next ones arrive. Throwing those away would be a waste. So keep them until the missing one is there.

## Your task

If the segment has data, their end has not come, and its seq is less than ROOM ahead of self.wanted, put the data into self.early under its seq. Then go through early, the nearest to self.wanted first. (0 can come after 4294967295, so use ahead.) What self.take accepts, remove.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.wanted = 7001
>>> c.on_data(Segment(80, 50000, 7006, 1000, ACK, 8000, b" you")); c.received
b''
>>> c.on_data(Segment(80, 50000, 7001, 1000, ACK, 8000, b"hello")); c.received
b'hello you'
```

## Predict

> The segments 1, 3, 4, 5 have arrived. Which number do you want, and what does the other end learn from that?

## Check

```bash
forja test tcp-ip-from-scratch --stage 34
```

Next: `forja stage tcp-ip-from-scratch 35`
