# Stage 29: Never mind

**Edit:** `loop.py` → `Loop.cancel`

## Context

Most alarms are set for something that should not happen, and are cancelled. To search one in the middle of a heap takes time. It is quicker to leave it there, without work.

## Your task

Set timer.work to None. The timer stays in the heap. If timer is None, do nothing.

## Example

```python
>>> loop = Loop(None, lambda: 100)
>>> timer = loop.later(5, print)
>>> loop.cancel(timer); timer.work is None, len(loop.timers)
(True, 1)
>>> loop.cancel(None)
```

## Predict

> A server sets and cancels 1000 alarms of 60 seconds each second. How many are in the heap?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 29
```

Next: `forja stage concurrent-servers-from-scratch 30`
