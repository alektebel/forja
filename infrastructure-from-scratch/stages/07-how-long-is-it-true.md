# Stage 7: How long is it true?

**Edit:** `cache.py` → `cache_seconds`

## Context

A copy in memory can become false. An owner may change a link. A code that does not exist may be created in a moment. But an expired link never comes back: its code is not used again.

## Your task

Return how long to keep the answer, in seconds: 5.0 if link is None, 600.0 if the link has expired at `now`, and 60.0 for any other link.

## Example

```python
>>> cache_seconds(Link('https://x.example', expires=110), now=100)
60.0
```

## Predict

> A code does not exist, and visitors ask for it again and again. What happens if you do not keep that answer at all?

## Check

```bash
forja test infrastructure-from-scratch --stage 7
```

Next: `forja stage infrastructure-from-scratch 8`
