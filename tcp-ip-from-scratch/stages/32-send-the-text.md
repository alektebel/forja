# Stage 32: Send the text

**Edit:** `connection.py` → `Connection.push`

## Context

The program has put its bytes into `todo`. A frame holds 1500 bytes, so they go out in pieces. The flag PSH tells the other end: give this to your program now.

## Your task

While there is something in self.todo and it is allowed: take the first bytes away, at most MSS and at most self.allowed(), and emit them with the flag PSH. If self.wanted is None, the connection is not open yet, so do nothing.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.wanted, c.window, c.todo = 7001, 1300, bytes(5000)
>>> c.push()
<50000->80 PSH+ACK seq=1000 ack=7001 window=8000 1000 bytes>
<50000->80 PSH+ACK seq=2000 ack=7001 window=8000 300 bytes>
>>> len(c.todo)
3700
```

## Predict

> When will the other 3700 bytes go out?

## Check

```bash
forja test tcp-ip-from-scratch --stage 32
```

Next: `forja stage tcp-ip-from-scratch 33`
