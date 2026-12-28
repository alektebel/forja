# Stage 48: And the next one?

**Edit:** `connection.py` → `Connection.fill_hole`

## Context

When a line is full, it often loses several segments. You have repeated the first one, and the answer confirms a part, but not all up to self.hole, which was on its way then. So the next one is lost too.

## Your task

on_segment calls this when something new was confirmed. Set self.repeats to 0. If self.hole is None, or self.oldest is there or ahead of it, set hole to None and return False. Otherwise resend, and return True.

## Not in this stage

- Newer programs let the other end list what it has, and repair all holes in one round.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.wanted, c.window = 7001, 8000
>>> c.emit(PSH, b"hello")
<50000->80 PSH+ACK seq=1000 ack=7001 window=8000 b'hello'>
>>> c.hole = 1005; c.fill_hole()
<50000->80 PSH+ACK seq=1000 ack=7001 window=8000 b'hello'>
True
>>> c.oldest = 1005; c.fill_hole(), c.hole
(False, None)
```

## Predict

> Ten segments of one window are lost. How long does the repair take?

## Check

```bash
forja test tcp-ip-from-scratch --stage 48
```

Next: `forja stage tcp-ip-from-scratch 49`
