# Stage 47: Three times the same

**Edit:** `connection.py` → `Connection.on_repeat`

## Context

Waiting for the alarm is slow. But there is a sign: each later segment that arrives makes the other end repeat what it still wants. Once or twice may be chance. Three times means: this one is lost.

## Your task

Count only if segment.ack is self.oldest, its size is 0, and something is in flight. Add 1 to self.repeats. When it is exactly 3 and self.hole is None, call self.slower(False) and resend. (hole is not None during a repair.)

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.wanted, c.window = 7001, 8000
>>> c.emit(PSH, b"hello")
<50000->80 PSH+ACK seq=1000 ack=7001 window=8000 b'hello'>
>>> for _ in range(3): c.on_repeat(Segment(80, 50000, 7001, 1000, ACK, 8000))
<50000->80 PSH+ACK seq=1000 ack=7001 window=8000 b'hello'>
```

## Predict

> Only 2 segments are in flight, and the first is lost. Will this function help?

## Check

```bash
forja test tcp-ip-from-scratch --stage 47
```

Next: `forja stage tcp-ip-from-scratch 48`
