# Stage 8: Is it still alive?

**Edit:** `store.py` → `Store.fresh`

## Context

A key should disappear at 5 o'clock. Must somebody wake up at 5? No: it is enough that nobody sees it afterwards. So each function asks here first.

## Your task

Return True if the key has a value that is still alive, otherwise False. If its end is in self.ends, and self.clock() has reached it, remove the key from both dicts first.

## Example

```python
>>> now = [0]
>>> store = Store(lambda: now[0])
>>> store.values[b"a"], store.ends[b"a"] = b"1", 5
>>> store.fresh(b"a")
True
>>> now[0] = 5
>>> store.fresh(b"a"), store.values
(False, {})
```

## Predict

> A million keys die at the same moment. How long does the server stop for it?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 8
```

Next: `forja stage concurrent-servers-from-scratch 9`
