# Stage 39: I do not know you

**Edit:** `connection.py` → `Connection.on_reset`

## Context

A computer was switched off and on again. Now it gets segments of a connection that it has forgotten, and answers with RST: this does not exist. But anybody could send you a RST, so look at the number.

## Your task

If self.wanted is None, the RST is right if it has an ACK and its ack is self.next. Otherwise it is right if its seq is self.wanted. If it is right, set self.dead to "reset".

## Not in this stage

- Real programs accept other numbers near the right one, but ask first.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.wanted = 7001
>>> c.on_reset(Segment(80, 50000, 5, 0, RST, 0)); c.dead
>>> c.on_reset(Segment(80, 50000, 7001, 0, RST, 0)); c.dead
'reset'
```

## Predict

> Somebody wants to break your connection and does not see your segments. How many numbers do they have to try?

## Check

```bash
forja test tcp-ip-from-scratch --stage 39
```

Next: `forja stage tcp-ip-from-scratch 40`
