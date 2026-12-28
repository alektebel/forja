# Stage 26: One at a time

**Edit:** `threads.py` → `Lock.take`

## Context

Between reading a number and writing it, another thread can come. Then one of two visitors is not counted. A lock helps: only one thread can have it, and the others wait.

## Your task

A generator: while self.taken is true, yield a function that returns True when the lock is free. Then set self.taken to True.

## Example

```python
>>> lock = Lock()
>>> list(lock.take()), lock.taken
([], True)
>>> wait = next(lock.take())
>>> wait(); lock.give(); wait()
False
True
```

## Predict

> Two threads wait for this lock, and it becomes free. Can both of them get it?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 26
```

Next: `forja stage concurrent-servers-from-scratch 27`
