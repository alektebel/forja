# Stage 11: Counting

**Edit:** `store.py` → `Store.add`

## Context

Many clients count visitors: read the number, add 1, write it. If each client did this alone, two could read the same number. So the store does it in one step.

## Your task

Add amount to the value. Both are digits in bytes. A key that is not there counts as 0. Store the new number as bytes, keep the end of the key, and return it as an int. If one of them is not a number, raise ValueError and change nothing.

## Example

```python
>>> store = Store(lambda: 0)
>>> store.values[b"n"] = b"41"
>>> store.add(b"n"), store.add(b"n", b"-2"), store.values
(42, 40, {b'n': b'40'})
```

## Predict

> Why not use self.set for the new number?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 11
```

Next: `forja stage concurrent-servers-from-scratch 12`
