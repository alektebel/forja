# Stage 52: Not longer than that

**Edit:** `future.py` → `within`

## Context

Everything that waits for others needs a limit. With threads that is hard. Here it is a timer that cancels a task.

## Your task

Run coro as a Task. After `seconds`, a timer cancels it. Return what the task returns. If the time was over, and the Cancelled that comes is task.error, raise TimeoutError. Let every other Cancelled through: then somebody cancelled us. At the end, always cancel the timer and the task.

## Example

```python
>>> world = World(); loop = Loop(poll_in(world), lambda: world.now)
>>> async def work():
...     try: await within(loop, 2, sleep(loop, 5))
...     except TimeoutError: print("too late", world.now)
>>> task = Task(loop, work()); loop.run()
too late 2.0
```

## Predict

> Somebody cancels the code that called within. Why must the inner task be cancelled too?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 52
```

Next: `forja stage concurrent-servers-from-scratch 53`
