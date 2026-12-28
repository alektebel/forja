# Stage 34: Turn, turn, turn

**Edit:** `loop.py` → `Loop.run`

## Context

This is the heart of nginx, Redis and Node.js. One loop, and everything else is a function that it calls.

## Your task

Turn as long as anything can still happen: there are readers, writers, or functions in self.waiting, or patience() is not None. Then return.

## Example

```python
>>> now = [0]
>>> def poll(readers, writers, seconds): now[0] += seconds; return [], []
>>> loop = Loop(poll, lambda: now[0])
>>> timer = loop.later(5, lambda: loop.later(2, lambda: print("the end")))
>>> loop.run(); now[0]
the end
7
```

## Predict

> One function needs 3 seconds for a calculation. Who notices it?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 34
```

Next: `forja stage concurrent-servers-from-scratch 35`
