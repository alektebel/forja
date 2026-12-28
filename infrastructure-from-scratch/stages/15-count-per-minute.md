# Stage 15: Count per minute

**Edit:** `limits.py` → `fixed_window`

## Context

One client asks for 300 codes a second, and everybody else gets slower. Give each client a limit, for example 100 requests in each minute.

## Your task

Cut time into windows of `seconds`. If this client already has `limit` requests in the current window, return False. Otherwise count this one in counts, under the key (client, window number), and return True.

## Example

```python
>>> counts = {}
>>> [fixed_window(counts, 'ann', now=5, limit=2, seconds=60) for _ in range(3)]
[True, True, False]
```

## Predict

> The limit is 100 per minute. How many can pass between second 59 and second 61?

## Check

```bash
forja test infrastructure-from-scratch --stage 15
```

Next: `forja stage infrastructure-from-scratch 16`
