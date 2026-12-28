# Stage 45: A value that will come

**Edit:** `future.py` → `Future.settle`

## Context

With functions that call functions, a simple story is cut into pieces. async and await put it together again. The base is a Future: a box for a value that comes later.

## Your task

If self.done is true, do nothing. Otherwise set done, value and error. Give each function in self.friends to loop.soon, and empty the list.

## Example

```python
>>> loop = Loop(None, lambda: 0); box = Future(loop)
>>> box.friends.append(lambda: print("it is here"))
>>> box.settle(5); box.settle(6); box.done, box.value
(True, 5)
>>> loop.run_soon()
it is here
```

## Predict

> An answer comes at the same moment as the timeout, and both call settle. Who wins?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 45
```

Next: `forja stage concurrent-servers-from-scratch 46`
