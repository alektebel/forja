# Stage 30: Ring

**Edit:** `loop.py` → `Loop.ring`

## Context

Alarms never ring early, but they can be late: while the loop does something else, it cannot look at the clock.

## Your task

First take all timers out of the heap whose time has come. Then call their work, the earliest first. Skip a timer without work. It may have been cancelled by an earlier one just now. Timers that they set now must wait for the next ring.

## Example

```python
>>> now = [0]
>>> loop = Loop(None, lambda: now[0])
>>> for s in (3, 1, 2, 9): timer = loop.later(s, lambda s=s: print("ring", s))
>>> loop.cancel(timer); now[0] = 3; loop.ring()
ring 1
ring 2
ring 3
```

## Predict

> What would happen with a function that sets a timer for 0 seconds again each time?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 30
```

Next: `forja stage concurrent-servers-from-scratch 31`
