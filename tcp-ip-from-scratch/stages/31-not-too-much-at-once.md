# Stage 31: Not too much at once

**Edit:** `connection.py` → `Connection.allowed`

## Context

They have told us how much room they have. What is on its way already will need some of it. There is a second limit, `speed`, for what the network can carry. It is large enough for now.

## Your task

Return how many more bytes may go out: the smaller one of self.window and self.speed (as a whole number), less the numbers between self.oldest and self.next. Never less than 0.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.window, c.next = 1500, 1400          # 400 are on their way
>>> c.allowed()
1100
```

## Predict

> The window can become smaller while segments are on their way. What does your function return then?

## Check

```bash
forja test tcp-ip-from-scratch --stage 31
```

Next: `forja stage tcp-ip-from-scratch 32`
