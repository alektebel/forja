# Stage 28: A list of alarms

**Edit:** `loop.py` → `Loop.later`

## Context

Now without threads. One loop serves everybody: it waits until some socket is ready, or until a time has come. For the times it needs a list, and always the next one first.

## Your task

Make a Timer for `seconds` from now, with work. Count up self.count, and use it as the number of the timer. Put the timer into self.timers with heapq.heappush, and return it.

## Example

```python
>>> loop = Loop(None, lambda: 100)
>>> late, soon = loop.later(5, print), loop.later(1, print)
>>> loop.timers[0] is soon, soon.when, soon.number
(True, 101, 2)
```

## Predict

> Why does a timer need a number too?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 28
```

Next: `forja stage concurrent-servers-from-scratch 29`
