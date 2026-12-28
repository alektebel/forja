# Stage 50: Sleep without stopping others

**Edit:** `future.py` → `sleep`

## Context

time.sleep(5) stops the whole loop, with all clients. This one stops only the code that calls it.

## Your task

Make a Future, and let loop.later settle it after `seconds`. Await it. If an error comes while you wait, cancel the timer.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> async def work(name, s): await sleep(loop, s); print(name, world.now)
>>> a, b = Task(loop, work("a", 3)), Task(loop, work("b", 1)); loop.run()
b 1.0
a 3.0
```

## Predict

> A thousand tasks sleep at the same time. How many threads is that?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 50
```

Next: `forja stage concurrent-servers-from-scratch 51`
