# Stage 8: Do not expire together

**Edit:** `cache.py` → `spread`

## Context

The service restarts and loads a thousand links in one second. 60 seconds later they all expire in the same second, and the database gets a thousand questions.

## Your task

Shorten seconds by a random part, at most a fifth. r is a random number from 0 to 1: with 0 nothing changes, with 1 a fifth is gone.

## Example

```python
>>> spread(60, 0.5)
54.0
```

## Predict

> Why do we shorten the time and never make it longer?

## Check

```bash
forja test infrastructure-from-scratch --stage 8
```

Next: `forja stage infrastructure-from-scratch 9`
