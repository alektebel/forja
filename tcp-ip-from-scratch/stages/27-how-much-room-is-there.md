# Stage 27: How much room is there?

**Edit:** `connection.py` → `Connection.free`

## Context

Now you build one end of a connection. Look at the list of facts at the top of the class first: all following stages use them. A program may read slowly. Then its bytes wait in `received`, and that must not grow for ever.

## Your task

Return how many more bytes fit: ROOM less those that wait in self.received. Never less than 0.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.received = b"hello"
>>> c.free()
7995
```

## Predict

> The other end learns this number with each segment. What should it do when it is 0?

## Check

```bash
forja test tcp-ip-from-scratch --stage 27
```

Next: `forja stage tcp-ip-from-scratch 28`
