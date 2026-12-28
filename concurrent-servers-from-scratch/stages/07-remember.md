# Stage 7: Remember

**Edit:** `store.py` → `Store.set`

## Context

The store is a dict, and a second dict says when a key has to die. Most keys live for ever, so they are only in the first one.

## Your task

Put the value into self.values. If the key had an end in self.ends, take it away: a new value lives for ever. Return "OK".

## Example

```python
>>> store = Store(lambda: 0)
>>> store.ends[b"a"] = 5
>>> store.set(b"a", b"1"), store.values, store.ends
('OK', {b'a': b'1'}, {})
```

## Predict

> Somebody forgets to remove the old end. When would they notice?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 7
```

Next: `forja stage concurrent-servers-from-scratch 8`
