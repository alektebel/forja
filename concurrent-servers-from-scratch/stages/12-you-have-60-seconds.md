# Stage 12: You have 60 seconds

**Edit:** `store.py` → `Store.expire`

## Context

A login should end after an hour, a copy of a page after a minute. The client says it once, and then nobody has to think of it.

## Your task

Let the key die `seconds` from now. seconds is digits in bytes. Return 1, or 0 if there is no such key. Raise ValueError if seconds is not a number, also when there is no such key.

## Example

```python
>>> store = Store(lambda: 100)
>>> store.values[b"a"] = b"1"
>>> store.expire(b"a", b"60"), store.ends
(1, {b'a': 160})
>>> store.expire(b"x", b"60")
0
```

## Predict

> What happens to a key with expire(key, b"-1")?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 12
```

Next: `forja stage concurrent-servers-from-scratch 13`
