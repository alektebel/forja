# Stage 46: Tell me when it is here

**Edit:** `future.py` → `Future.then`

## Context

Somebody wants to know when the value comes. Perhaps it is here already. Then nobody will call settle again, and they would wait for ever.

## Your task

If this is settled, give work to loop.soon. Otherwise add it to self.friends.

## Example

```python
>>> loop = Loop(None, lambda: 0); box = Future(loop)
>>> box.then(lambda: print("first")); box.settle(5)
>>> box.then(lambda: print("second")); loop.run_soon()
first
second
```

## Predict

> Why not call work() at once if the value is here?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 46
```

Next: `forja stage concurrent-servers-from-scratch 47`
