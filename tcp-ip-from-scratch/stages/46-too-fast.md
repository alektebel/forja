# Stage 46: Too fast

**Edit:** `connection.py` → `Connection.slower`

## Context

When a line is full, it throws segments away. So a loss means: too fast. In 1986 the internet almost stopped, because everybody repeated and nobody went slower. This rule saved it.

## Your task

All that is on its way may be lost, so set self.hole to self.next. Set self.enough to half of what is on its way (from self.oldest to self.next), but at least 2 * MSS. If `silence` is true, no answer came at all: set self.speed to MSS. Otherwise set it to self.enough.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.next = 9000              # 8000 bytes are on their way
>>> c.slower(True); c.speed, c.enough
(1000, 4000.0)
>>> c.slower(False); c.speed
4000.0
```

## Predict

> Radio loses segments without being full. What does this rule do there?

## Check

```bash
forja test tcp-ip-from-scratch --stage 46
```

Next: `forja stage tcp-ip-from-scratch 47`
