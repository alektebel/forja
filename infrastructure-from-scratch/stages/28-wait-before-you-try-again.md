# Stage 28: Wait before you try again

**Edit:** `faults.py` → `backoff`

## Context

The database hiccups. A thousand callers fail together, all wait one second, and all come back together. So each must wait a different time, and longer after each failure.

## Your task

The longest wait after attempt 0 is 0.1 seconds, and it doubles with each attempt, up to 5. Return a part of it: r is a random number from 0 to 1.

## Example

```python
>>> backoff(2, r=1)
0.4
>>> backoff(2, r=0.5)
0.2
```

## Predict

> Without the limit of 5, how long could attempt 20 wait?

## Check

```bash
forja test infrastructure-from-scratch --stage 28
```

Next: `forja stage infrastructure-from-scratch 29`
