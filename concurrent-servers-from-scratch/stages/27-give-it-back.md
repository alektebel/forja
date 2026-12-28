# Stage 27: Give it back

**Edit:** `threads.py` → `add_safely`

## Context

A thread that takes a lock and never gives it back stops everybody. This happens when an error comes in between. So the way back has to be safe.

## Your task

A generator: take the lock with `yield from`, then `yield from add_slowly(store, key)`. Give the lock back at the end, also after an error. But never give back a lock that you did not get.

## Example

```python
>>> store = Store(lambda: 0); lock = Lock(); threads = Threads(World())
>>> for i in range(3): threads.start(add_safely(lock, store, b"n"))
>>> threads.run(lambda ready: ready[-1]), store.values, lock.taken
(True, {b'n': b'3'}, False)
```

## Predict

> A thread needs two locks, and another one needs the same two. How can both wait for ever?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 27
```

Next: `forja stage concurrent-servers-from-scratch 28`
