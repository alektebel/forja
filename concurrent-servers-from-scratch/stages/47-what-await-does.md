# Stage 47: What await does

**Edit:** `future.py` → `Future.__await__`

## Context

`await box` calls box.__await__(), which has to be a generator. What it yields comes out of coro.send(None): so the code stops here. When it goes on, it goes on here.

## Your task

A generator. If the value is not here, `yield self` once. After that, raise self.error if there is one, otherwise return self.value.

## Example

```python
>>> box = Future(Loop(None, lambda: 0))
>>> async def double(): return 2 * await box
>>> coro = double(); coro.send(None) is box
True
>>> box.settle(21)
>>> try: coro.send(None)
... except StopIteration as end: print(end.value)
42
```

## Predict

> Who has to call coro.send(None) again, and when?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 47
```

Next: `forja stage concurrent-servers-from-scratch 48`
