# Stage 48: Run the code

**Edit:** `future.py` → `Task.step`

## Context

A Task runs an async function. coro.send(None) lets it go on until its next await, and returns the Future it waits for. At the end it raises StopIteration.

## Your task

Send None, or throw(error) if there is one. What comes back is self.wants: with then(), call self.step() when it is settled, but only if self.wants is still the same Future. On StopIteration, settle with end.value. On another Exception, settle with this error.

## Example

```python
>>> loop = Loop(None, lambda: 0); box = Future(loop)
>>> async def double(): return 2 * await box
>>> task = Task(loop, double()); loop.run_soon(); task.done, task.wants is box
(False, True)
>>> box.settle(21); loop.run_soon(); task.value
42
```

## Predict

> A Task is a Future too. What can you do because of that?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 48
```

Next: `forja stage concurrent-servers-from-scratch 49`
