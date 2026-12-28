# Stage 35: Say no early

**Edit:** `faults.py` → `should_refuse`

## Context

The queue is long. A visitor would wait 30 seconds, but leaves after one. You would do the work for nobody, and the next one waits even longer.

## Your task

Work out how long a new request would wait: `waiting` requests are ahead, and `workers` of them are handled at once, each batch in `seconds`. Return True if that is more than `patience`.

## Example

```python
>>> should_refuse(waiting=100, workers=10, seconds=0.05, patience=0.4)
True
```

## Predict

> 100 are waiting, 10 are handled at once, and each takes 0.05 seconds. How long is the wait?

## Check

```bash
forja test infrastructure-from-scratch --stage 35
```

Next: `forja stage infrastructure-from-scratch 36`
