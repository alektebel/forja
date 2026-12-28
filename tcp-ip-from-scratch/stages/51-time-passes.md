# Stage 51: Time passes

**Edit:** `stack.py` → `Stack.tick`

## Context

Everything happens when something arrives. But if nothing arrives any more, somebody has to look at the clock.

## Your task

Call on_time of each connection. After that, keep only those in self.connections that are not over().

## Example

```python
>>> world = World(); wire = Wire(world)
>>> stack = Stack(world, [Card(wire, "02:00:00:00:00:01", "10.0.1.2", "10.0.1.0/24")])
>>> c = stack.connect("10.0.1.1", 80)
>>> stack.tick(); len(stack.connections)
1
>>> c.dead = "reset"; stack.tick(); len(stack.connections)
0
```

## Predict

> tick is called 100 times a second. What gets worse if you call it only once a second?

## Check

```bash
forja test tcp-ip-from-scratch --stage 51
```

Next: `forja stage tcp-ip-from-scratch 52`
