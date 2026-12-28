# Stage 10: Forget

**Edit:** `store.py` → `Store.delete`

## Context

The client wants to know if there was something to delete. With several keys, a number says more than yes or no.

## Your task

Remove these keys from both dicts. Return how many of them were alive.

## Example

```python
>>> store = Store(lambda: 0)
>>> store.values.update({b"a": b"1", b"b": b"2"})
>>> store.delete(b"a", b"x", b"b", b"b")
2
```

## Predict

> Two clients delete the same key at the same time, and each looks at the number. What can they build with that?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 10
```

Next: `forja stage concurrent-servers-from-scratch 11`
