# Stage 35: Try, but do not wait

**Edit:** `events.py` → `attempt`

## Context

A function that the loop calls must never wait. setblocking(False) makes a socket impatient: in place of waiting, recv, send and accept raise BlockingIOError.

## Your task

Return work(*args). If it raises BlockingIOError, return None. Let all other errors through.

## Example

```python
>>> def busy(): raise BlockingIOError
>>> attempt(busy) is None, attempt(max, 3, 5)
(True, 5)
```

## Predict

> recv can return b"" or attempt can return None. What does each mean?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 35
```

Next: `forja stage concurrent-servers-from-scratch 36`
