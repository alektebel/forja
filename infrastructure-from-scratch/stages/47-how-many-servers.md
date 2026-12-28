# Stage 47: How many servers?

**Edit:** `service.py` → `servers_needed`

## Context

Before you rent machines, do the sum. 1000 requests a second that take 0.2 seconds each means that 200 are being handled at any moment.

## Your task

Work out how many requests are handled at once. Each server has `slots`, but plan to use only 70% of them. Round up to whole servers, then add one, because one may fail.

## Not in this stage

- Computers round: 42 / 2.8 gives a tiny bit more than 15, and then you get one server too many. That is on the safe side.

## Example

```python
>>> servers_needed(rate=1000, seconds=0.2, slots=50)
7
```

## Predict

> The service becomes twice as slow, with the same traffic. How many servers do you need now?

## Check

```bash
forja test infrastructure-from-scratch --stage 47
```

Next: `forja stage infrastructure-from-scratch 48`
