# Stage 23: Is it really down?

**Edit:** `balance.py` → `observe`

## Context

Every second you ask each server if it is well. One lost answer is not a dead server. If you believe every single answer, servers jump in and out all day.

## Your task

health.up is what we believe, and health.streak counts the checks in a row that say the opposite. After 3 bad ones, it is down. After 2 good ones, it is up again. A check that agrees sets the streak to 0, and so does a change.

## Example

```python
>>> health = Health()
>>> for ok in (False, False, False): observe(health, ok)
>>> health.up
False
```

## Predict

> The answers are bad, bad, good, bad, bad. Is the server down?

## Check

```bash
forja test infrastructure-from-scratch --stage 23
```

Next: `forja stage infrastructure-from-scratch 24`
