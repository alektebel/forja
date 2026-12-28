# Stage 33: What is new in it?

**Edit:** `connection.py` → `Connection.take`

## Context

Data arrives. It may be exactly what you want. But it may also be a repetition, or a mix of old and new, because the other end cannot know what you have.

## Your task

If `seq` is ahead of self.wanted, something is missing before it: return False. Otherwise skip what you have already, and add the rest to self.received, but only as much as self.free(). Move self.wanted by what was added, and return True.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.wanted = 7001
>>> c.take(7001, b"hello"), c.take(7004, b"lo you"), c.take(7050, b"!")
(True, True, False)
>>> c.received, c.wanted
(b'hello you', 7010)
```

## Predict

> The same segment arrives twice. What does the second one change?

## Check

```bash
forja test tcp-ip-from-scratch --stage 33
```

Next: `forja stage tcp-ip-from-scratch 34`
