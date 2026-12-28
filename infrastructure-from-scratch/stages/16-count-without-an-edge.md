# Stage 16: Count without an edge

**Edit:** `limits.py` → `sliding_count`

## Context

With windows, a client can send 100 requests at second 59 and 100 more at second 61. Remembering every request would fix that, but costs memory. An estimate is enough.

## Your task

Estimate the requests in the last `seconds` seconds. This window counts fully. The previous one counts only for the part of it that is still inside: all of it when a window begins, half of it halfway, almost nothing at the end.

## Example

```python
>>> sliding_count(before=100, current=20, now=90, seconds=60)
70.0
```

## Predict

> At second 61, with 100 before and 1 now: does the client look calm or busy?

## Check

```bash
forja test infrastructure-from-scratch --stage 16
```

Next: `forja stage infrastructure-from-scratch 17`
