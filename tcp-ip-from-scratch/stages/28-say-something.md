# Stage 28: Say something

**Edit:** `connection.py` → `Connection.emit`

## Context

Each segment that leaves goes through this function. It says where we are (`next`), what we want from the other end (`wanted`), and how much room we have.

## Your task

Add ACK to the flags if self.wanted is not None. Transmit a Segment with seq self.next, ack self.wanted (or 0) and window self.free(). If its size is not 0: add a Flight(segment, self.clock()) to self.flight, and move self.next by the size. After 4294967295 comes 0. If flight was empty, also set self.alarm to self.clock() + self.timeout.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.emit(SYN)
<50000->80 SYN seq=1000 ack=0 window=8000 b''>
>>> c.next, len(c.flight), c.alarm
(1001, 1, 1.0)
```

## Predict

> You send SYN, and then 5 bytes. Which number does the first byte have?

## Check

```bash
forja test tcp-ip-from-scratch --stage 28
```

Next: `forja stage tcp-ip-from-scratch 29`
