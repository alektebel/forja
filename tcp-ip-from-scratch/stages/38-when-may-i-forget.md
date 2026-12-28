# Stage 38: When may I forget?

**Edit:** `connection.py` → `Connection.over`

## Context

Both have said goodbye, and you sent the last ACK. Did it arrive? You will never know. If not, they repeat their FIN, and somebody must be there to answer. So the one who closed first waits for a minute.

## Your task

Return True if self.dead is set. Otherwise both ends must have finished (self.ended, self.closed), and nothing may be in flight. If self.waits is true, also WAIT seconds must have passed since self.heard.

## Not in this stage

- This state is called TIME-WAIT. It also keeps old segments from getting into a new connection with the same ports.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 100.0)
>>> c.ended = c.closed = c.waits = True
>>> c.heard = 50.0; c.over()
False
>>> c.heard = 40.0; c.over()
True
```

## Predict

> A server closes first, a thousand times a second. How many connections does it have to remember?

## Check

```bash
forja test tcp-ip-from-scratch --stage 38
```

Next: `forja stage tcp-ip-from-scratch 39`
