# Stage 41: How long do you wait?

**Edit:** `connection.py` → `Connection.on_time`

## Context

No answer comes. Is it lost, or only slow? You cannot know. So you wait for a while, then repeat, and then wait twice as long. If the network is too full, this helps it.

## Your task

If self.dead, or before self.alarm, do nothing. If something is in flight: add 1 to self.tries. If that is more than TRIES, set self.dead to "no answer" and stop. Otherwise later(self.slower, True) and self.resend(). With nothing in flight, later(self.probe). At the end, the next alarm is in self.timeout * 2 ** self.tries seconds, 60 at most.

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

> A thousand computers send into a full network, and all repeat after exactly one second. What happens?

## Check

```bash
forja test tcp-ip-from-scratch --stage 41
```

Next: `forja stage tcp-ip-from-scratch 42`
