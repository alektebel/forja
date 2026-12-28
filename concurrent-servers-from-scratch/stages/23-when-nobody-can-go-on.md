# Stage 23: When nobody can go on

**Edit:** `threads.py` → `Threads.run`

## Context

If all threads wait, the computer can rest until something happens: bytes come, or time is over. In our world, world.step() goes to the next event, and returns False if there is none.

## Your task

Step until no threads are left, then return True. If a step returns False, call self.world.step(). If that returns False too, nothing will ever happen: return False.

## Example

```python
>>> world = World(); world.at(5, lambda: None)
>>> def sleeper():
...     yield lambda: world.now >= 5
...     print("awake at", world.now)
>>> threads = Threads(world); threads.start(sleeper()); threads.run()
awake at 5.0
True
```

## Predict

> Two threads wait for each other. What does run return?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 23
```

Next: `forja stage concurrent-servers-from-scratch 24`
