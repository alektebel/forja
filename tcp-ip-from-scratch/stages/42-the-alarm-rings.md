# Stage 42: The alarm rings

**Edit:** `connection.py` → `Connection.on_time`

## Context

This is called a hundred times a second. Usually it is too early. If the alarm is over and no answer has come, somebody must act, but not for ever.

## Your task

If self.dead, or before self.alarm, do nothing. If something is in flight, add 1 to self.tries. If that is more than TRIES, set self.dead to "no answer" and return. Otherwise later(self.slower, True), self.resend() and self.wait_longer(). If nothing is in flight, later(self.probe). In both cases, the next alarm is self.timeout from now.

## Example

```python
>>> times = [0.0]
>>> c = Connection(50000, 80, 1000, print, lambda: times[-1])
>>> c.emit(SYN)
<50000->80 SYN seq=1000 ack=0 window=8000 b''>
>>> times.append(1.0); c.on_time(); c.alarm
<50000->80 SYN seq=1000 ack=0 window=8000 b''>
3.0
```

## Predict

> After 12 tries without an answer, how many minutes have passed?

## Check

```bash
forja test tcp-ip-from-scratch --stage 42
```

Next: `forja stage tcp-ip-from-scratch 43`
