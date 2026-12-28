# Stage 50: Two bad minutes

**Edit:** `service.py` → `Service.visit`

## Context

The last required stage: a dead database and a client that asks for 300 codes a second. Run `python3 run.py` when it passes, and compare it with the service you had at stage 4.

## Your task

If the limiter makes the client wait, return (429, None). Otherwise get the link with read_or_stale around read_through, which uses self.load. If that is Unavailable, return (503, None). Else return respond(link, time).

## Example

```python
>>> await service.visit('ann', 'code1')
(302, 'https://code1.example')
```

## Predict

> The database is down for 70 seconds. Guess first, then run it: what share of the visitors gets their link?

## Check

```bash
forja test infrastructure-from-scratch --stage 50
```

Next: `forja stage infrastructure-from-scratch 51`
