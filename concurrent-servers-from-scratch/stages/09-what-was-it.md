# Stage 9: What was it?

**Edit:** `store.py` → `Store.get`

## Context

The most frequent question to a store. A dead key must look exactly like one that never existed.

## Your task

Return the value of the key, or None if there is none that is alive.

## Example

```python
>>> store = Store(lambda: 7)
>>> store.values.update({b"a": b"1", b"b": b"2"})
>>> store.ends[b"b"] = 5
>>> store.get(b"a"), store.get(b"b"), store.get(b"c")
(b'1', None, None)
```

## Predict

> get changes the dict when a key is dead. When could that be dangerous?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 9
```

Next: `forja stage concurrent-servers-from-scratch 10`
