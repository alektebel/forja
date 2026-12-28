# Stage 13: How much longer?

**Edit:** `store.py` → `Store.left`

## Context

Redis calls this TTL, time to live. The answer is one number, so two special cases need numbers that cannot be a time.

## Your task

Return how many seconds the key still lives, rounded with round(). -1 if it lives for ever, -2 if there is no such key.

## Example

```python
>>> store = Store(lambda: 100)
>>> store.values.update({b"a": b"1", b"b": b"2"})
>>> store.ends[b"a"] = 107.2
>>> store.left(b"a"), store.left(b"b"), store.left(b"x")
(7, -1, -2)
```

## Predict

> left returned 7. Can you be sure that the key is there in 6 seconds?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 13
```

Next: `forja stage concurrent-servers-from-scratch 14`
