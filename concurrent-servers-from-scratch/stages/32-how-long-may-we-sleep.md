# Stage 32: How long may we sleep?

**Edit:** `loop.py` → `Loop.patience`

## Context

A bad loop asks again and again: is there something? It needs a whole processor to do nothing. A good one sleeps exactly until the next thing can happen.

## Your task

Return 0 if something is in self.waiting. Otherwise the seconds until the next timer that has work, at least 0. If there is none, None: a socket will wake us. Timers without work at the top of the heap can be thrown away.

## Example

```python
>>> loop = Loop(None, lambda: 100)
>>> loop.patience() is None
True
>>> first, second = loop.later(2, print), loop.later(5, print)
>>> loop.patience(); loop.cancel(first); loop.patience()
2
5
```

## Predict

> What happens if you return 0 in place of None?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 32
```

Next: `forja stage concurrent-servers-from-scratch 33`
