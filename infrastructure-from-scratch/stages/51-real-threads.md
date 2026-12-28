# Stage 51: Real threads

**Edit:** `threads.py` → `SafeLimiter.check` · optional

## Context

Optional, and only on your own computer: Python in a browser usually has no threads. Until now a task could only stop at an `await`. A real thread can stop between reading a number and writing it back.

## Your task

Return what self.limiter.check(client, now) returns, but make sure that only one thread is inside at any time. Use self.lock.

## Example

```python
>>> SafeLimiter(Limiter(rate=1, size=1)).check('ann', 0)
0
```

## Predict

> Two threads read 'one token left' at the same moment. How many requests pass?

## Check

```bash
forja test infrastructure-from-scratch --stage 51
```

You finished the course.
