# Stage 14: The keys that nobody asks for

**Edit:** `store.py` → `Store.sweep`

## Context

A dead key that nobody asks for stays in memory for ever. A server that runs for months gets fuller and fuller. So sometimes somebody has to look at all of them.

## Your task

Remove all dead keys. Return how many there were.

## Example

```python
>>> store = Store(lambda: 7)
>>> store.values.update({b"a": b"1", b"b": b"2", b"c": b"3"})
>>> store.ends.update({b"a": 5, b"b": 9})
>>> store.sweep(), store.values
(1, {b'b': b'2', b'c': b'3'})
```

## Predict

> Redis looks only at a few keys at a time. Why not at all of them?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 14
```

Next: `forja stage concurrent-servers-from-scratch 15`
