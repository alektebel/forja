# Stage 17: Tokens come back

**Edit:** `limits.py` → `refill`

## Context

A better idea: each client has a bucket of tokens, and a request costs one. Tokens come back at a steady rate, so a short burst is fine and a long one is not.

## Your task

Return the tokens at `now`. There were `tokens` at the time `last`, and `rate` more come each second. The bucket holds at most `size`.

## Example

```python
>>> refill(tokens=1, last=10, now=12, rate=3, size=5)
5
```

## Predict

> A client sleeps for a week. How many requests can it send at once when it wakes up?

## Check

```bash
forja test infrastructure-from-scratch --stage 17
```

Next: `forja stage infrastructure-from-scratch 18`
