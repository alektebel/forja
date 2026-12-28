# Stage 37: They have finished

**Edit:** `connection.py` → `Connection.on_fin`

## Context

Their FIN has a number, the one after their last byte. If you still miss something before it, it is not time yet. They will send it again.

## Your task

If the segment has a FIN, their end is not known yet, and the FIN has exactly the number self.wanted, set self.ended to True and move self.wanted by one. The FIN comes after the data in the same segment.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.wanted = 7010
>>> c.on_fin(Segment(80, 50000, 7001, 1000, FIN | ACK, 8000)); c.ended
False
>>> c.on_fin(Segment(80, 50000, 7001, 1000, FIN | ACK, 8000, b"hello you")); c.ended, c.wanted
(True, 7011)
```

## Predict

> A segment brings 9 bytes and a FIN, but you had room for only 5 bytes. What happens to the FIN?

## Check

```bash
forja test tcp-ip-from-scratch --stage 37
```

Next: `forja stage tcp-ip-from-scratch 38`
