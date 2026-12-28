# Stage 44: Hello? Is there room now?

**Edit:** `connection.py` → `Connection.probe`

## Context

They said: no room. So you stopped. Later they say: there is room again, and this message gets lost. Now both wait for each other, for ever. Unless you ask.

## Your task

If there is something in self.todo, self.window is 0 and self.wanted is known, take one byte from todo and emit it with PSH. They have to answer, and the answer has their window.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.wanted, c.window, c.todo = 7001, 0, b"hello"
>>> c.probe()
<50000->80 PSH+ACK seq=1000 ack=7001 window=8000 b'h'>
>>> c.todo
b'ello'
```

## Predict

> The other end has no room for this byte either. What happens to it?

## Check

```bash
forja test tcp-ip-from-scratch --stage 44
```

Next: `forja stage tcp-ip-from-scratch 45`
