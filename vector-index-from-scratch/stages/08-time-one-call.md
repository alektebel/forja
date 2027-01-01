# Stage 8: Time one call

**Edit:** `measure.py` → `timed`

## Context

Work is the algorithm's cost; time is what a user waits, and it includes the interpreter. bench.py times builds and searches with a real clock; the checks use a pretend one.

## Your task

Read clock(), call fn() once, read clock() again. Return (what fn returned, the seconds between).

## Example

```python
>>> clock = Clock()
>>> timed(lambda: clock.tick(3.0) or 'done', clock)
('done', 3.0)
```

## Predict

> If you read the clock only after fn(), what do you get?

## Check

```bash
forja test vector-index-from-scratch --stage 8
```

Next: `forja stage vector-index-from-scratch 9`
