# Stage 49: Stop, please

**Edit:** `future.py` → `Task.cancel`

## Context

To stop code from outside is dangerous: it may hold a file, or a lock. So we raise an error where it waits. Then its `finally` can clean up.

## Your task

If the task is not done, forget what it wants: self.wants = None. Soon, and only if it is not done by then, call self.step(Cancelled()).

## Example

```python
>>> loop = Loop(None, lambda: 0)
>>> async def wait():
...     try: await Future(loop)
...     finally: print("clean up")
>>> task = Task(loop, wait()); loop.run_soon(); task.cancel(); loop.run_soon()
clean up
>>> task.error
Cancelled()
```

## Predict

> Real threads cannot be stopped like this. Why not?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 49
```

Next: `forja stage concurrent-servers-from-scratch 50`
