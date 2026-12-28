# Stage 4: Answer a visit

**Edit:** `links.py` → `respond`

## Context

A browser visits a code. The answer has a status: 302 sends it on, 404 means there is no such link, 410 means there was one.

## Your task

Return (302, url) for a link that works, (404, None) if link is None, and (410, None) if it has expired. At the exact second when it expires, it is over.

## Example

```python
>>> respond(Link('https://x.example', expires=60), now=59)
(302, 'https://x.example')
```

## Predict

> A link expired a year ago. Why is it better to answer 410 than 404?

## Check

```bash
forja test infrastructure-from-scratch --stage 4
```

Next: `forja stage infrastructure-from-scratch 5`
