# Stage 17: Whatever comes in

**Edit:** `visit.py` → `Visit.hear`

## Context

A piece from the network can hold half a command, or three. What is not complete has to wait for the next piece, and each visit needs its own place for it.

## Your task

Add data to self.came. While the visit is not over and take_command finds a command, keep the rest in self.came, and reply. Skip empty lists. If take_command raises ValueError, write it into self.out as an answer, and set self.over.

## Example

```python
>>> visit = Visit(Store(lambda: 0))
>>> visit.hear(b"PING\r\nPING\r\nPI"); visit.out, visit.came
(b'+PONG\r\n+PONG\r\n', b'PI')
>>> visit.hear(b"NG\r\n"); visit.out
b'+PONG\r\n+PONG\r\n+PONG\r\n'
```

## Predict

> After a mistake in the language the visit is over. Why not go on with the next command?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 17
```

Next: `forja stage concurrent-servers-from-scratch 18`
