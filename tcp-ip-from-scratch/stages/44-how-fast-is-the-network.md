# Stage 44: How fast is the network?

**Edit:** `connection.py` → `Connection.faster`

## Context

They have room for a lot, but a slow line between you may not. Nobody tells you. So you begin with little, and as long as everything arrives, you try more.

## Your task

If self.speed is below self.enough, add `confirmed` to it, but at most MSS. Otherwise add MSS * MSS / self.speed: a small part, which makes about one MSS for each round.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.speed, c.enough = 2000.0, 3000.0
>>> c.faster(1000); c.speed
3000.0
>>> c.faster(1000); round(c.speed, 1)
3333.3
```

## Predict

> speed is 2000, and everything arrives. How large is it after 5 rounds, if enough is very large?

## Check

```bash
forja test tcp-ip-from-scratch --stage 44
```

Next: `forja stage tcp-ip-from-scratch 45`
