# Stage 31: Not now, but soon

**Edit:** `loop.py` → `Loop.run_soon`

## Context

Sometimes a function should be called, but not in the middle of another one. Then it waits in a row until the next turn.

## Your task

Call the functions in self.waiting, the first one first, and remove them. If they add new ones, those wait for the next turn.

## Example

```python
>>> loop = Loop(None, lambda: 0)
>>> def again(): print("again"); loop.soon(again)
>>> loop.soon(again); loop.soon(lambda: print("b"))
>>> loop.run_soon()
again
b
>>> len(loop.waiting)
1
```

## Predict

> What would happen to the clients if you went on until self.waiting is empty?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 31
```

Next: `forja stage concurrent-servers-from-scratch 32`
