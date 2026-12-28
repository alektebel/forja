# Stage 36: Goodbye

**Edit:** `connection.py` → `Connection.finish`

## Context

When the program has said everything, it closes. The other end must learn this, but only after all the data. It may still have something to say, so each direction ends for itself.

## Your task

Do something only if self.closing is true, self.closed is not, self.todo is empty and self.wanted is known. Then set self.closed to True, and self.waits to whether their end has not come yet. Emit a FIN.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.wanted, c.closing = 7001, True
>>> c.finish()
<50000->80 FIN+ACK seq=1000 ack=7001 window=8000 b''>
>>> c.finish(), c.closed, c.waits
(None, True, True)
```

## Predict

> What would happen if the FIN had no number of its own, and got lost?

## Check

```bash
forja test tcp-ip-from-scratch --stage 36
```

Next: `forja stage tcp-ip-from-scratch 37`
